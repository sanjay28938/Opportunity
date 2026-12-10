from datetime import datetime, timezone, timedelta
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import desc, func, select, and_, or_
from sqlalchemy.orm import Session

from app.models.idea_board import (
    BoardIdea,
    BoardReaction,
    BoardComment,
    BoardJoinRequest,
    BoardTeamMember,
    BoardTeamSpace,
    BoardUpdate,
    Report,
)
from app.models.user import User
from app.schemas.idea_board import (
    AuthorDisplayInfo,
    BoardCommentResponse,
    BoardIdeaDetailResponse,
    BoardIdeaListItem,
    BoardJoinRequestResponse,
    BoardReactionSummary,
    BoardTeamMemberResponse,
    BoardTeamSpaceResponse,
    BoardUpdateResponse,
    CollegeIdeasStatsResponse,
    ReportResponse,
    BoardIdeaCreate,
    BoardIdeaUpdate,
    BoardCommentCreate,
    BoardJoinRequestCreate,
    BoardProgressUpdateCreate,
    BoardTeamSpaceUpdate,
    BoardReportCreate,
    BoardReportReview,
)
from app.services import audit_service, notification_service


def _resolve_college_id(user: User, explicit_college_id: int | None = None) -> int:
    if user.role not in ("student", "college_admin", "head_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Campus idea board access is restricted to enrolled students and authorized administrators.",
        )
    if user.role == "head_admin" and explicit_college_id:
        return explicit_college_id
    if user.college_id:
        return user.college_id
    if user.role == "head_admin":
        return explicit_college_id or 1
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="You must be registered with a college to access the campus idea board.",
    )


def _is_college_scoped_admin(user: User, idea_college_id: int) -> bool:
    """Returns True only for head_admin globally or college_admin for their own institution."""
    if user.role == "head_admin":
        return True
    if user.role == "college_admin" and user.college_id is not None:
        return user.college_id == idea_college_id
    return False


def _check_rate_limit(db: Session, user_id: int, action_type: str, max_allowed: int) -> None:
    now = datetime.now(timezone.utc)
    midnight = datetime(now.year, now.month, now.day, tzinfo=timezone.utc)

    if action_type == "idea":
        count = db.scalar(
            select(func.count(BoardIdea.id)).where(
                BoardIdea.author_id == user_id,
                BoardIdea.created_at >= midnight,
            )
        ) or 0
    elif action_type == "comment":
        count = db.scalar(
            select(func.count(BoardComment.id)).where(
                BoardComment.user_id == user_id,
                BoardComment.created_at >= midnight,
            )
        ) or 0
    elif action_type == "join_request":
        count = db.scalar(
            select(func.count(BoardJoinRequest.id)).where(
                BoardJoinRequest.requester_id == user_id,
                BoardJoinRequest.created_at >= midnight,
            )
        ) or 0
    elif action_type == "report":
        count = db.scalar(
            select(func.count(Report.id)).where(
                Report.reporter_id == user_id,
                Report.created_at >= midnight,
            )
        ) or 0
    else:
        count = 0

    if count >= max_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Daily limit reached for {action_type}s ({max_allowed} per day). Please try again tomorrow.",
        )


def _build_author_info(author: User, idea: BoardIdea, viewer: User) -> AuthorDisplayInfo:
    is_author = viewer.id == author.id
    is_admin = _is_college_scoped_admin(viewer, idea.college_id)

    if is_author:
        display_name = author.full_name
        real_name = author.full_name
        real_email = author.email
    elif is_admin:
        display_name = f"{author.full_name} ({idea.display_nickname})"
        real_name = author.full_name
        real_email = author.email
    elif idea.reveal_name:
        display_name = author.full_name
        real_name = author.full_name
        real_email = None
    else:
        display_name = idea.display_nickname
        real_name = None
        real_email = None

    return AuthorDisplayInfo(
        id=author.id,
        display_name=display_name,
        display_nickname=idea.display_nickname,
        real_name=real_name,
        real_email=real_email,
        is_name_revealed=idea.reveal_name,
        is_author=is_author,
    )


def _build_reaction_summary(idea: BoardIdea, viewer: User) -> BoardReactionSummary:
    great_idea = 0
    i_can_help = 0
    needs_closer = 0
    user_reactions: list[str] = []

    for r in idea.reactions:
        if r.type == "great_idea":
            great_idea += 1
        elif r.type == "i_can_help":
            i_can_help += 1
        elif r.type == "needs_a_closer_look":
            needs_closer += 1

        if r.user_id == viewer.id:
            user_reactions.append(r.type)

    return BoardReactionSummary(
        great_idea_count=great_idea,
        i_can_help_count=i_can_help,
        needs_a_closer_look_count=needs_closer,
        user_reactions=user_reactions,
    )


# -----------------------------------------------------------------------------
# Idea Management
# -----------------------------------------------------------------------------

def create_idea(db: Session, user: User, payload: BoardIdeaCreate) -> BoardIdeaListItem:
    college_id = _resolve_college_id(user)
    _check_rate_limit(db, user.id, "idea", max_allowed=5)

    help_needed_dict = payload.help_needed.model_dump()

    idea = BoardIdea(
        author_id=user.id,
        college_id=college_id,
        title=payload.title,
        problem=payload.problem,
        help_needed=help_needed_dict,
        stage=payload.stage,
        tags=payload.tags,
        display_nickname=payload.display_nickname,
        reveal_name=payload.reveal_name,
        consent_featured=payload.consent_featured,
        status="open",
    )
    db.add(idea)
    db.flush()

    # Automatically add author as team owner
    owner_member = BoardTeamMember(
        idea_id=idea.id,
        user_id=user.id,
        role="owner",
    )
    db.add(owner_member)

    # Automatically create team space
    team_space = BoardTeamSpace(
        idea_id=idea.id,
        notes="",
        links=[],
        updated_by_id=user.id,
    )
    db.add(team_space)

    db.commit()
    db.refresh(idea)

    author_info = _build_author_info(user, idea, user)
    reaction_summary = _build_reaction_summary(idea, user)

    return BoardIdeaListItem(
        id=idea.id,
        college_id=idea.college_id,
        title=idea.title,
        problem=idea.problem,
        help_needed=idea.help_needed,
        stage=idea.stage,
        tags=idea.tags,
        author=author_info,
        status=idea.status,
        is_featured=idea.is_featured,
        consent_featured=idea.consent_featured,
        reactions_summary=reaction_summary,
        comment_count=0,
        team_size=1,
        created_at=idea.created_at,
    )


def list_ideas(
    db: Session,
    user: User,
    stage: str | None = None,
    tag: str | None = None,
    search: str | None = None,
    featured_only: bool = False,
    status_filter: str | None = None,
    college_id: int | None = None,
) -> list[BoardIdeaListItem]:
    target_college = _resolve_college_id(user, explicit_college_id=college_id)

    stmt = select(BoardIdea).where(BoardIdea.college_id == target_college)

    is_admin = _is_college_scoped_admin(user, target_college)
    if not is_admin:
        # Students only see open, closed, or archived (not hidden by moderator)
        stmt = stmt.where(BoardIdea.status != "hidden")
        if status_filter:
            stmt = stmt.where(BoardIdea.status == status_filter)
    else:
        if status_filter and status_filter != "all":
            stmt = stmt.where(BoardIdea.status == status_filter)

    if stage and stage != "all":
        stmt = stmt.where(BoardIdea.stage == stage)

    if featured_only:
        stmt = stmt.where(BoardIdea.is_featured.is_(True))

    if search:
        pattern = f"%{search.strip().lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(BoardIdea.title).like(pattern),
                func.lower(BoardIdea.problem).like(pattern),
                func.lower(BoardIdea.display_nickname).like(pattern),
            )
        )

    # Order: featured first, then newest
    stmt = stmt.order_by(desc(BoardIdea.is_featured), desc(BoardIdea.created_at))
    ideas = db.scalars(stmt).all()

    results: list[BoardIdeaListItem] = []
    for idea in ideas:
        if tag and tag.lower() not in [t.lower() for t in (idea.tags or [])]:
            continue

        author_info = _build_author_info(idea.author, idea, user)
        reaction_summary = _build_reaction_summary(idea, user)

        visible_comments = [c for c in idea.comments if c.status == "visible" or is_admin]

        results.append(
            BoardIdeaListItem(
                id=idea.id,
                college_id=idea.college_id,
                title=idea.title,
                problem=idea.problem,
                help_needed=idea.help_needed,
                stage=idea.stage,
                tags=idea.tags,
                author=author_info,
                status=idea.status,
                is_featured=idea.is_featured,
                consent_featured=idea.consent_featured,
                reactions_summary=reaction_summary,
                comment_count=len(visible_comments),
                team_size=len(idea.team_members),
                created_at=idea.created_at,
            )
        )

    return results


def get_idea_detail(db: Session, user: User, idea_id: int) -> BoardIdeaDetailResponse:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    user_college = _resolve_college_id(user)
    is_admin = _is_college_scoped_admin(user, idea.college_id)

    if not is_admin and idea.college_id != user_college:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Idea not found in your college.",
        )

    if not is_admin and idea.status == "hidden":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea is no longer available.")

    # Determine user team role
    user_team_role = None
    for member in idea.team_members:
        if member.user_id == user.id:
            user_team_role = member.role
            break

    # Determine user join request status
    user_join_request_status = None
    for req in idea.join_requests:
        if req.requester_id == user.id:
            user_join_request_status = req.status
            break

    is_team_member = user_team_role is not None
    can_access_private_space = is_team_member or is_admin

    # Comments
    comment_responses: list[BoardCommentResponse] = []
    for c in idea.comments:
        if c.status == "hidden" and not is_admin:
            continue
        c_author_name = c.author.full_name if (c.author_id == idea.author_id and idea.reveal_name) or is_admin or c.author_id == user.id else (
            idea.display_nickname if c.author_id == idea.author_id else f"Student #{c.author_id}"
        )
        comment_responses.append(
            BoardCommentResponse(
                id=c.id,
                idea_id=c.idea_id,
                author_id=c.author_id,
                author_name=c_author_name,
                content=c.content,
                is_helpful=c.is_helpful,
                status=c.status,
                created_at=c.created_at,
            )
        )

    # Team members
    team_member_responses: list[BoardTeamMemberResponse] = [
        BoardTeamMemberResponse(
            id=m.id,
            user_id=m.user_id,
            full_name=m.user.full_name if (can_access_private_space or idea.reveal_name or m.user_id == user.id) else f"Member #{m.user_id}",
            role=m.role,
            joined_at=m.joined_at,
        )
        for m in idea.team_members
    ]

    # Updates
    update_responses: list[BoardUpdateResponse] = [
        BoardUpdateResponse(
            id=u.id,
            idea_id=u.idea_id,
            author_id=u.author_id,
            author_name=u.author.full_name if (can_access_private_space or idea.reveal_name or u.author_id == user.id) else f"Team Member",
            title=u.title,
            content=u.content,
            created_at=u.created_at,
        )
        for u in idea.updates
    ]

    # Join requests (only visible to team members / admins)
    join_request_responses: list[BoardJoinRequestResponse] = []
    if can_access_private_space:
        for r in idea.join_requests:
            join_request_responses.append(
                BoardJoinRequestResponse(
                    id=r.id,
                    idea_id=r.idea_id,
                    requester_id=r.requester_id,
                    requester_name=r.requester.full_name,
                    requester_email=r.requester.email if (user_team_role == "owner" or is_admin) else None,
                    skill_offered=r.skill_offered,
                    message=r.message,
                    status=r.status,
                    created_at=r.created_at,
                )
            )

    # Team space (only visible to team members / admins)
    team_space_response = None
    if can_access_private_space and idea.team_space:
        team_space_response = BoardTeamSpaceResponse(
            idea_id=idea.id,
            notes=idea.team_space.notes,
            links=idea.team_space.links,
            updated_at=idea.team_space.updated_at,
            updated_by_name=idea.team_space.updated_by.full_name if idea.team_space.updated_by else None,
        )

    author_info = _build_author_info(idea.author, idea, user)
    reaction_summary = _build_reaction_summary(idea, user)

    return BoardIdeaDetailResponse(
        id=idea.id,
        college_id=idea.college_id,
        title=idea.title,
        problem=idea.problem,
        help_needed=idea.help_needed,
        stage=idea.stage,
        tags=idea.tags,
        author=author_info,
        status=idea.status,
        is_featured=idea.is_featured,
        consent_featured=idea.consent_featured,
        reactions_summary=reaction_summary,
        comment_count=len(comment_responses),
        team_size=len(team_member_responses),
        created_at=idea.created_at,
        updated_at=idea.updated_at,
        comments=comment_responses,
        team_members=team_member_responses,
        updates=update_responses,
        user_team_role=user_team_role,
        user_join_request_status=user_join_request_status,
        join_requests=join_request_responses,
        team_space=team_space_response,
    )


def update_idea(db: Session, user: User, idea_id: int, payload: BoardIdeaUpdate) -> BoardIdeaListItem:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    _resolve_college_id(user)
    is_admin = _is_college_scoped_admin(user, idea.college_id)
    if idea.author_id != user.id and not is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only edit your own idea.")

    if payload.title is not None:
        idea.title = payload.title
    if payload.problem is not None:
        idea.problem = payload.problem
    if payload.help_needed is not None:
        idea.help_needed = payload.help_needed.model_dump()
    if payload.stage is not None:
        idea.stage = payload.stage
    if payload.tags is not None:
        idea.tags = payload.tags
    if payload.display_nickname is not None:
        idea.display_nickname = payload.display_nickname
    if payload.reveal_name is not None:
        idea.reveal_name = payload.reveal_name
    if payload.consent_featured is not None:
        idea.consent_featured = payload.consent_featured
    if payload.status is not None:
        idea.status = payload.status

    idea.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(idea)

    author_info = _build_author_info(idea.author, idea, user)
    reaction_summary = _build_reaction_summary(idea, user)

    return BoardIdeaListItem(
        id=idea.id,
        college_id=idea.college_id,
        title=idea.title,
        problem=idea.problem,
        help_needed=idea.help_needed,
        stage=idea.stage,
        tags=idea.tags,
        author=author_info,
        status=idea.status,
        is_featured=idea.is_featured,
        consent_featured=idea.consent_featured,
        reactions_summary=reaction_summary,
        comment_count=len(idea.comments),
        team_size=len(idea.team_members),
        created_at=idea.created_at,
    )


# -----------------------------------------------------------------------------
# Reactions (No downvotes, toggling)
# -----------------------------------------------------------------------------

def toggle_reaction(db: Session, user: User, idea_id: int, reaction_type: str) -> BoardReactionSummary:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    user_college = _resolve_college_id(user)
    if not _is_college_scoped_admin(user, idea.college_id) and idea.college_id != user_college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found in your college.")

    existing = db.scalar(
        select(BoardReaction).where(
            BoardReaction.idea_id == idea_id,
            BoardReaction.user_id == user.id,
            BoardReaction.type == reaction_type,
        )
    )

    if existing:
        db.delete(existing)
        db.commit()
    else:
        reaction = BoardReaction(
            idea_id=idea_id,
            user_id=user.id,
            type=reaction_type,
        )
        db.add(reaction)
        db.commit()

    db.refresh(idea)
    return _build_reaction_summary(idea, user)


# -----------------------------------------------------------------------------
# Comments
# -----------------------------------------------------------------------------

def create_comment(db: Session, user: User, idea_id: int, payload: BoardCommentCreate) -> BoardCommentResponse:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    user_college = _resolve_college_id(user)
    is_admin = _is_college_scoped_admin(user, idea.college_id)
    if not is_admin and idea.college_id != user_college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found in your college.")

    _check_rate_limit(db, user.id, "comment", max_allowed=30)

    comment = BoardComment(
        idea_id=idea_id,
        user_id=user.id,
        content=payload.content,
        status="visible",
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)

    # Notify author if not self
    if idea.author_id != user.id:
        notification_service.create_notification(
            db=db,
            user_id=idea.author_id,
            title="New comment on your idea",
            message=f"Someone commented on your idea '{idea.title}'",
            type="board_comment",
            college_id=idea.college_id,
            link=f"/ideas/{idea.id}",
        )

    author_name = user.full_name if idea.reveal_name or is_admin else (
        idea.display_nickname if user.id == idea.author_id else f"Student #{user.id}"
    )

    return BoardCommentResponse(
        id=comment.id,
        idea_id=comment.idea_id,
        author_id=comment.user_id,
        author_name=author_name,
        content=comment.content,
        is_helpful=comment.is_helpful,
        status=comment.status,
        created_at=comment.created_at,
    )


# -----------------------------------------------------------------------------
# Join Requests & Team Formation
# -----------------------------------------------------------------------------

def create_join_request(db: Session, user: User, idea_id: int, payload: BoardJoinRequestCreate) -> BoardJoinRequestResponse:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    user_college = _resolve_college_id(user)
    if not _is_college_scoped_admin(user, idea.college_id) and idea.college_id != user_college:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found in your college.")

    if idea.author_id == user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are the creator of this idea.")

    # Check if already a team member
    existing_member = db.scalar(
        select(BoardTeamMember).where(
            BoardTeamMember.idea_id == idea_id,
            BoardTeamMember.user_id == user.id,
        )
    )
    if existing_member:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You are already a team member.")

    # Check existing pending request
    existing_req = db.scalar(
        select(BoardJoinRequest).where(
            BoardJoinRequest.idea_id == idea_id,
            BoardJoinRequest.requester_id == user.id,
            BoardJoinRequest.status == "pending",
        )
    )
    if existing_req:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You already have a pending join request for this idea.")

    _check_rate_limit(db, user.id, "join_request", max_allowed=10)

    req = BoardJoinRequest(
        idea_id=idea_id,
        requester_id=user.id,
        skill_offered=payload.skill_offered,
        message=payload.message,
        status="pending",
    )
    db.add(req)
    db.commit()
    db.refresh(req)

    # Notify author
    notification_service.create_notification(
        db=db,
        user_id=idea.author_id,
        title="New collaboration request",
        message=f"{user.full_name} requested to join '{idea.title}' offering {payload.skill_offered}.",
        type="board_join_request",
        college_id=idea.college_id,
        link=f"/ideas/{idea.id}",
    )

    return BoardJoinRequestResponse(
        id=req.id,
        idea_id=req.idea_id,
        requester_id=req.requester_id,
        requester_name=user.full_name,
        requester_email=user.email,
        skill_offered=req.skill_offered,
        message=req.message,
        status=req.status,
        created_at=req.created_at,
    )


def review_join_request(
    db: Session,
    user: User,
    idea_id: int,
    request_id: int,
    action: str,
) -> BoardJoinRequestResponse:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    _resolve_college_id(user)
    is_admin = _is_college_scoped_admin(user, idea.college_id)
    if idea.author_id != user.id and not is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only the idea creator can review join requests.")

    req = db.get(BoardJoinRequest, request_id)
    if not req or req.idea_id != idea_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Join request not found.")

    if req.status != "pending":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Request is already {req.status}.")

    req.status = action
    req.updated_at = datetime.now(timezone.utc)

    if action == "accepted":
        # Add to team members if not already
        existing_member = db.scalar(
            select(BoardTeamMember).where(
                BoardTeamMember.idea_id == idea_id,
                BoardTeamMember.user_id == req.requester_id,
            )
        )
        if not existing_member:
            member = BoardTeamMember(
                idea_id=idea_id,
                user_id=req.requester_id,
                role="member",
            )
            db.add(member)

        # Notify requester
        notification_service.create_notification(
            db=db,
            user_id=req.requester_id,
            title="Collaboration request accepted!",
            message=f"You have been accepted into the team for '{idea.title}'. You now have access to the private team space.",
            type="board_join_accepted",
            college_id=idea.college_id,
            link=f"/ideas/{idea.id}",
        )
    elif action == "declined":
        notification_service.create_notification(
            db=db,
            user_id=req.requester_id,
            title="Collaboration request update",
            message=f"Your request to join '{idea.title}' was declined.",
            type="board_join_declined",
            college_id=idea.college_id,
            link=f"/ideas/{idea.id}",
        )

    db.commit()
    db.refresh(req)

    return BoardJoinRequestResponse(
        id=req.id,
        idea_id=req.idea_id,
        requester_id=req.requester_id,
        requester_name=req.requester.full_name,
        requester_email=req.requester.email,
        skill_offered=req.skill_offered,
        message=req.message,
        status=req.status,
        created_at=req.created_at,
    )


# -----------------------------------------------------------------------------
# Private Team Space
# -----------------------------------------------------------------------------

def get_team_space(db: Session, user: User, idea_id: int) -> BoardTeamSpaceResponse:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    _resolve_college_id(user)
    is_admin = _is_college_scoped_admin(user, idea.college_id)
    is_member = any(m.user_id == user.id for m in idea.team_members)

    if not is_admin and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Private team space is accessible only to confirmed team members and college administrators.",
        )

    space = idea.team_space
    if not space:
        space = BoardTeamSpace(idea_id=idea_id, notes="", links=[], updated_by_id=user.id)
        db.add(space)
        db.commit()
        db.refresh(space)

    return BoardTeamSpaceResponse(
        idea_id=space.idea_id,
        notes=space.notes,
        links=space.links,
        updated_at=space.updated_at,
        updated_by_name=space.updated_by.full_name if space.updated_by else None,
    )


def update_team_space(db: Session, user: User, idea_id: int, payload: BoardTeamSpaceUpdate) -> BoardTeamSpaceResponse:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    _resolve_college_id(user)
    is_admin = _is_college_scoped_admin(user, idea.college_id)
    is_member = any(m.user_id == user.id for m in idea.team_members)

    if not is_admin and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Private team space can only be updated by confirmed team members.",
        )

    space = idea.team_space
    if not space:
        space = BoardTeamSpace(idea_id=idea_id)
        db.add(space)

    space.notes = payload.notes
    space.links = [link.model_dump() for link in payload.links]
    space.updated_by_id = user.id
    space.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(space)

    return BoardTeamSpaceResponse(
        idea_id=space.idea_id,
        notes=space.notes,
        links=space.links,
        updated_at=space.updated_at,
        updated_by_name=user.full_name,
    )


# -----------------------------------------------------------------------------
# Progress Updates
# -----------------------------------------------------------------------------

def create_progress_update(db: Session, user: User, idea_id: int, payload: BoardProgressUpdateCreate) -> BoardUpdateResponse:
    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    _resolve_college_id(user)
    is_admin = _is_college_scoped_admin(user, idea.college_id)
    is_member = any(m.user_id == user.id for m in idea.team_members)

    if not is_admin and not is_member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team members can publish progress updates.",
        )

    update = BoardUpdate(
        idea_id=idea_id,
        author_id=user.id,
        title=payload.title,
        content=payload.content,
    )
    db.add(update)
    db.commit()
    db.refresh(update)

    # Notify other team members
    for m in idea.team_members:
        if m.user_id != user.id:
            notification_service.create_notification(
                db=db,
                user_id=m.user_id,
                title=f"New progress update on {idea.title}",
                message=f"{user.full_name} posted: {payload.title}",
                type="board_update",
                college_id=idea.college_id,
                link=f"/ideas/{idea.id}",
            )

    return BoardUpdateResponse(
        id=update.id,
        idea_id=update.idea_id,
        author_id=update.author_id,
        author_name=user.full_name,
        title=update.title,
        content=update.content,
        created_at=update.created_at,
    )


# -----------------------------------------------------------------------------
# Safety, Reports, and Moderation
# -----------------------------------------------------------------------------

def submit_report(
    db: Session,
    user: User,
    payload: BoardReportCreate,
    idea_id: int | None = None,
) -> ReportResponse:
    college_id = _resolve_college_id(user)
    _check_rate_limit(db, user.id, "report", max_allowed=10)

    # Validate target exists, belongs to the same college, and aligns with the route idea_id
    target_snippet = None
    if payload.target_type == "idea":
        if idea_id is not None and payload.target_id != idea_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Report target_id must match the route idea_id.",
            )
        target = db.get(BoardIdea, payload.target_id)
        if not target or (user.role != "head_admin" and target.college_id != college_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found in your college.")
        target_snippet = target.title
    elif payload.target_type == "comment":
        target = db.get(BoardComment, payload.target_id)
        if not target or (user.role != "head_admin" and target.idea.college_id != college_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found in your college.")
        if idea_id is not None and target.idea_id != idea_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reported comment does not belong to the route idea_id.",
            )
        target_snippet = target.content[:100]
    elif payload.target_type == "update":
        target = db.get(BoardUpdate, payload.target_id)
        if not target or (user.role != "head_admin" and target.idea.college_id != college_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Update not found in your college.")
        if idea_id is not None and target.idea_id != idea_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Reported update does not belong to the route idea_id.",
            )
        target_snippet = target.title

    report = Report(
        reporter_id=user.id,
        college_id=college_id,
        target_type=payload.target_type,
        target_id=payload.target_id,
        reason=payload.reason,
        details=payload.details,
        status="pending",
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return ReportResponse(
        id=report.id,
        reporter_id=report.reporter_id,
        reporter_name=user.full_name,
        college_id=report.college_id,
        target_type=report.target_type,
        target_id=report.target_id,
        target_snippet=target_snippet,
        reason=report.reason,
        details=report.details,
        status=report.status,
        action_taken=report.action_taken,
        created_at=report.created_at,
        reviewed_at=report.reviewed_at,
    )


def list_reports(db: Session, user: User, status_filter: str | None = None) -> list[ReportResponse]:
    if user.role not in ["college_admin", "head_admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    college_id = _resolve_college_id(user)
    stmt = select(Report).where(Report.college_id == college_id)
    if status_filter and status_filter != "all":
        stmt = stmt.where(Report.status == status_filter)

    stmt = stmt.order_by(desc(Report.created_at))
    reports = db.scalars(stmt).all()

    results: list[ReportResponse] = []
    for r in reports:
        snippet = None
        if r.target_type == "idea":
            idea = db.get(BoardIdea, r.target_id)
            if idea:
                snippet = idea.title
        elif r.target_type == "comment":
            comment = db.get(BoardComment, r.target_id)
            if comment:
                snippet = comment.content[:100]
        elif r.target_type == "update":
            update = db.get(BoardUpdate, r.target_id)
            if update:
                snippet = update.title

        results.append(
            ReportResponse(
                id=r.id,
                reporter_id=r.reporter_id,
                reporter_name=r.reporter.full_name if r.reporter else "Unknown",
                college_id=r.college_id,
                target_type=r.target_type,
                target_id=r.target_id,
                target_snippet=snippet,
                reason=r.reason,
                details=r.details,
                status=r.status,
                action_taken=r.action_taken,
                created_at=r.created_at,
                reviewed_at=r.reviewed_at,
            )
        )

    return results


def review_report(db: Session, user: User, report_id: int, payload: BoardReportReview) -> ReportResponse:
    if user.role not in ["college_admin", "head_admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    report = db.get(Report, report_id)
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    if not _is_college_scoped_admin(user, report.college_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="College Administrators may only review reports belonging to their own institution.",
        )

    report.status = payload.status
    report.action_taken = payload.action_taken
    report.reviewed_by_id = user.id
    report.reviewed_at = datetime.now(timezone.utc)

    # Perform moderation action if requested
    if payload.hide_target:
        if report.target_type == "idea":
            idea = db.get(BoardIdea, report.target_id)
            if idea:
                idea.status = "hidden"
                audit_service.log_event(
                    db=db,
                    action="idea_board_hide_idea",
                    actor_user=user,
                    target_user_id=idea.author_id,
                    target_college_id=idea.college_id,
                    details={"idea_id": idea.id, "report_id": report.id, "reason": report.reason},
                )
        elif report.target_type == "comment":
            comment = db.get(BoardComment, report.target_id)
            if comment:
                comment.status = "hidden"
                audit_service.log_event(
                    db=db,
                    action="idea_board_hide_comment",
                    actor_user=user,
                    target_user_id=comment.user_id,
                    target_college_id=report.college_id,
                    details={"comment_id": comment.id, "report_id": report.id, "reason": report.reason},
                )

    if payload.remove_target:
        if report.target_type == "idea":
            idea = db.get(BoardIdea, report.target_id)
            if idea:
                audit_service.log_event(
                    db=db,
                    action="idea_board_remove_idea",
                    actor_user=user,
                    target_user_id=idea.author_id,
                    target_college_id=idea.college_id,
                    details={"idea_id": idea.id, "title": idea.title, "report_id": report.id},
                )
                db.delete(idea)
        elif report.target_type == "comment":
            comment = db.get(BoardComment, report.target_id)
            if comment:
                audit_service.log_event(
                    db=db,
                    action="idea_board_remove_comment",
                    actor_user=user,
                    target_user_id=comment.user_id,
                    target_college_id=report.college_id,
                    details={"comment_id": comment.id, "report_id": report.id},
                )
                db.delete(comment)

    audit_service.log_event(
        db=db,
        action="idea_board_review_report",
        actor_user=user,
        target_college_id=report.college_id,
        details={"report_id": report.id, "status": payload.status, "action_taken": payload.action_taken},
    )

    db.commit()
    db.refresh(report)

    return ReportResponse(
        id=report.id,
        reporter_id=report.reporter_id,
        reporter_name=report.reporter.full_name if report.reporter else "Unknown",
        college_id=report.college_id,
        target_type=report.target_type,
        target_id=report.target_id,
        reason=report.reason,
        details=report.details,
        status=report.status,
        action_taken=report.action_taken,
        created_at=report.created_at,
        reviewed_at=report.reviewed_at,
    )


def feature_idea(db: Session, user: User, idea_id: int, is_featured: bool) -> BoardIdeaListItem:
    if user.role not in ["college_admin", "head_admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    if not _is_college_scoped_admin(user, idea.college_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="College Administrators may only feature ideas belonging to their own institution.",
        )

    if is_featured and not idea.consent_featured:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The author has not granted consent to feature this idea on the college board.",
        )

    idea.is_featured = is_featured
    db.commit()
    db.refresh(idea)

    audit_service.log_event(
        db=db,
        action="idea_board_feature_idea" if is_featured else "idea_board_unfeature_idea",
        actor_user=user,
        target_user_id=idea.author_id,
        target_college_id=idea.college_id,
        details={"idea_id": idea.id, "is_featured": is_featured},
    )

    author_info = _build_author_info(idea.author, idea, user)
    reaction_summary = _build_reaction_summary(idea, user)

    return BoardIdeaListItem(
        id=idea.id,
        college_id=idea.college_id,
        title=idea.title,
        problem=idea.problem,
        help_needed=idea.help_needed,
        stage=idea.stage,
        tags=idea.tags,
        author=author_info,
        status=idea.status,
        is_featured=idea.is_featured,
        consent_featured=idea.consent_featured,
        reactions_summary=reaction_summary,
        comment_count=len(idea.comments),
        team_size=len(idea.team_members),
        created_at=idea.created_at,
    )


def moderate_idea_status(db: Session, user: User, idea_id: int, status_action: str) -> BoardIdeaListItem:
    if user.role not in ["college_admin", "head_admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    idea = db.get(BoardIdea, idea_id)
    if not idea:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Idea not found.")

    if not _is_college_scoped_admin(user, idea.college_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="College Administrators may only moderate ideas belonging to their own institution.",
        )

    if status_action == "remove":
        audit_service.log_event(
            db=db,
            action="idea_board_remove_idea",
            actor_user=user,
            target_user_id=idea.author_id,
            target_college_id=idea.college_id,
            details={"idea_id": idea.id, "title": idea.title},
        )
        db.delete(idea)
        db.commit()
        # Return empty tombstone
        return BoardIdeaListItem(
            id=idea_id,
            college_id=user.college_id or 1,
            title="Removed",
            problem="Removed by administrator",
            help_needed={},
            stage="concept",
            tags=[],
            author=_build_author_info(user, idea, user),
            status="removed",
            is_featured=False,
            consent_featured=False,
            reactions_summary=BoardReactionSummary(),
            comment_count=0,
            team_size=0,
            created_at=datetime.now(timezone.utc),
        )
    else:
        idea.status = status_action  # e.g. "hidden" or "open"
        db.commit()
        db.refresh(idea)

        audit_service.log_event(
            db=db,
            action=f"idea_board_{status_action}_idea",
            actor_user=user,
            target_user_id=idea.author_id,
            target_college_id=idea.college_id,
            details={"idea_id": idea.id, "status": status_action},
        )

        author_info = _build_author_info(idea.author, idea, user)
        reaction_summary = _build_reaction_summary(idea, user)

        return BoardIdeaListItem(
            id=idea.id,
            college_id=idea.college_id,
            title=idea.title,
            problem=idea.problem,
            help_needed=idea.help_needed,
            stage=idea.stage,
            tags=idea.tags,
            author=author_info,
            status=idea.status,
            is_featured=idea.is_featured,
            consent_featured=idea.consent_featured,
            reactions_summary=reaction_summary,
            comment_count=len(idea.comments),
            team_size=len(idea.team_members),
            created_at=idea.created_at,
        )


# -----------------------------------------------------------------------------
# College Admin Stats
# -----------------------------------------------------------------------------

def get_college_stats(db: Session, user: User, explicit_college_id: int | None = None) -> CollegeIdeasStatsResponse:
    if user.role not in ["college_admin", "head_admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")

    college_id = _resolve_college_id(user, explicit_college_id=explicit_college_id)

    total_ideas = db.scalar(
        select(func.count(BoardIdea.id)).where(BoardIdea.college_id == college_id)
    ) or 0

    pending_reports = db.scalar(
        select(func.count(Report.id)).where(
            Report.college_id == college_id,
            Report.status == "pending",
        )
    ) or 0

    # Teams formed: ideas with >= 2 team members
    college_ideas = db.scalars(select(BoardIdea).where(BoardIdea.college_id == college_id)).all()
    teams_formed = sum(1 for idea in college_ideas if len(idea.team_members) >= 2)

    # Active teams: ideas with status == 'open' and updates in last 30 days or >= 2 members
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    active_teams = 0
    for idea in college_ideas:
        if idea.status == "open":
            has_recent_updates = any(u.created_at >= thirty_days_ago for u in idea.updates)
            if len(idea.team_members) >= 2 or has_recent_updates:
                active_teams += 1

    return CollegeIdeasStatsResponse(
        total_ideas=total_ideas,
        teams_formed=teams_formed,
        active_teams=active_teams,
        pending_reports_count=pending_reports,
    )
