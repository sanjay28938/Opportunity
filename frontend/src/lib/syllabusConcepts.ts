export type Model3DType =
  | "box_model_css"
  | "git_branches"
  | "react_vdom"
  | "full_stack_architecture"
  | "spring_boot_layers"
  | "jvm_memory_gc"
  | "python_asyncio_gil"
  | "memory_stack_heap"
  | "sql_relational_joins"
  | "binary_tree"
  | "graph_network"
  | "dynamic_programming"
  | "data_analytics_cube"
  | "neural_network_ai"
  | "cloud_containers"
  | "data_pipeline";

export interface CodeSnippet {
  language: string;
  title: string;
  code: string;
  explanation: string;
  output?: string;
}

export interface ArchitectureLayer {
  name: string;
  role: string;
  technology: string;
  details: string;
}

export interface ConceptDetail {
  title: string;
  domain: string;
  modelType: Model3DType;
  modelLabel: string;
  modelDescription: string;
  summary: string;
  theory: {
    overview: string;
    howItWorks: string[];
    realWorldUseCases: string[];
    interviewTips: string[];
  };
  codeSnippets: CodeSnippet[];
  layers: ArchitectureLayer[];
}

export const CURATED_CONCEPTS: Record<string, ConceptDetail> = {
  // =========================================================================
  // TRACK 1: FULL-STACK WEB DEVELOPER
  // =========================================================================

  // 1. CSS Box Model & Layout
  "css box model": {
    title: "CSS Box Model & 3D Layout Geometry",
    domain: "Full-Stack Web Developer",
    modelType: "box_model_css",
    modelLabel: "3D Concentric Box Model & Spacing",
    modelDescription: "Interactive 3D representation of Margin, Border, Padding, and Content boxes with flex/grid alignment planes.",
    summary: "Every visible element rendered in the browser is a rectangular box structured from inside out: Content, Padding, Border, and Margin.",
    theory: {
      overview: "The CSS Box Model is the foundation of web layout. Browsers compute the physical footprint of elements by aggregating content dimensions, inner padding offsets, border strokes, and outer margins. Using 'box-sizing: border-box' standardizes layout calculations so width and height encompass padding and border.",
      howItWorks: [
        "1. Content Box: Contains text, images, or child elements. Sized by 'width' and 'height'.",
        "2. Padding Box: Transparent breathing room clearing space around the content, inside any border.",
        "3. Border Box: A solid, dashed, or colored frame enclosing the content and padding.",
        "4. Margin Box: Transparent outer clearance separating this element from sibling elements.",
        "5. Margin Collapsing: Adjacent vertical margins collapse into a single margin equal to the maximum of the two.",
      ],
      realWorldUseCases: [
        "Pixel-perfect responsive navigation headers and cards with fluid auto-fit grids.",
        "Preventing horizontal scrollbar overflow bugs on mobile viewports by enforcing 'box-sizing: border-box'.",
        "Spacing design systems: establishing consistent 4px/8px layout grids across micro-frontends.",
      ],
      interviewTips: [
        "Explain 'box-sizing: content-box' (default) vs. 'box-sizing: border-box' (standard production practice).",
        "Describe Margin Collapsing rules: when does it occur (block elements in normal flow) and how to prevent it (padding, flex, grid, or overflow hidden).",
        "Explain the difference between inline, block, and inline-block display modes.",
      ],
    },
    codeSnippets: [
      {
        language: "css",
        title: "Standard Modern Box-Sizing Reset & Card Layout",
        code: `/* 1. Global Box-Sizing Reset */
*, *::before, *::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

/* 2. Responsive Card Demonstrating Box Model */
.feature-card {
  width: 100%;
  max-width: 380px;
  
  /* Content Area */
  background-color: #0f172a;
  color: #f8fafc;
  
  /* Inner Padding Box */
  padding: 24px;
  
  /* Border Box */
  border: 2px solid #6366f1;
  border-radius: 16px;
  
  /* Outer Margin Box */
  margin: 16px auto;
  
  box-shadow: 0 10px 25px -5px rgba(99, 102, 241, 0.3);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.feature-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 20px 30px -10px rgba(99, 102, 241, 0.5);
}`,
        explanation: "Applies universal border-box calculation so 24px padding does not push card width beyond 380px.",
        output: "Rendered card: exact total width 380px with 24px inner breathing space.",
      },
    ],
    layers: [
      {
        name: "Margin Layer (Outer)",
        role: "External Spacing & Sibling Separation",
        technology: "CSS margin, auto centering",
        details: "Clears space outside the border. Transparent area that collapses vertically with adjacent block elements.",
      },
      {
        name: "Border Layer",
        role: "Visible Boundary Frame",
        technology: "CSS border, border-radius",
        details: "Surrounds padding and content. Renders stroke thickness, color, and curved corner radii.",
      },
      {
        name: "Padding Layer",
        role: "Internal Content Clearance",
        technology: "CSS padding (px, rem, %)",
        details: "Creates breathing room inside the border. Inherits the background color of the element.",
      },
      {
        name: "Content Core",
        role: "Text, Media & Child Nodes",
        technology: "DOM Nodes, width, height",
        details: "The innermost core holding strings, child components, SVG icons, and media elements.",
      },
    ],
  },

  // 2. Git Branching & Merging
  "git branches": {
    title: "Git Branching Graph & Commit Tree Mechanics",
    domain: "Full-Stack Web Developer",
    modelType: "git_branches",
    modelLabel: "3D Directed Acyclic Graph (DAG) of Git Commits",
    modelDescription: "Interactive 3D Git commit tree showing main branch, feature branches, SHA commit pointers, and PR merge heads.",
    summary: "Git tracks project history as an immutable directed acyclic graph (DAG) of commit snapshots connected by parent references.",
    theory: {
      overview: "Unlike systems that track file diffs, Git stores snapshots of the entire repository index at every commit. A branch is simply a lightweight, movable pointer to a 40-character SHA-1/SHA-256 commit hash. Merging integrates divergent branches through fast-forward or three-way recursive merges.",
      howItWorks: [
        "1. Working Directory: Files you edit in your IDE.",
        "2. Staging Area (Index): Snapshot of changes prepared for the next commit via 'git add'.",
        "3. Commit Object: Stores author metadata, parent commit hash, and root tree snapshot via 'git commit'.",
        "4. HEAD Pointer: Symbolic reference pointing to the currently checked-out branch or commit.",
        "5. Branching & Merging: Creating a branch costs O(1) time (writing 41 bytes to .git/refs/heads/).",
      ],
      realWorldUseCases: [
        "GitHub Pull Request workflows with protected main branch and CI/CD status checks.",
        "Feature toggles and parallel developer sprints without colliding on production releases.",
        "Bisecting regressions: using 'git bisect' binary search across commits to pinpoint bugs in minutes.",
      ],
      interviewTips: [
        "Explain 'git merge' (preserves history with merge commit) vs. 'git rebase' (rewrites commit history linearly).",
        "What is a 'detached HEAD' state? (HEAD points directly to a commit hash rather than a named branch).",
        "How does Git resolve a merge conflict when two developers modify the same line?",
      ],
    },
    codeSnippets: [
      {
        language: "bash",
        title: "Standard Production Feature Branch & Rebase Workflow",
        code: `# 1. Fetch latest remote main and branch off
git checkout main
git pull origin main
git checkout -b feature/auth-flow

# 2. Stage and commit incremental logical changes
git add src/lib/auth.ts src/components/LoginModal.tsx
git commit -m "feat(auth): add multi-tab session authentication with fallback"

# 3. Pull latest main changes and rebase to keep linear history
git fetch origin main
git rebase origin/main

# 4. Push to remote and open Pull Request
git push -u origin feature/auth-flow`,
        explanation: "Demonstrates clean branch isolation, atomic commit conventions, and conflict-free linear rebasing.",
        output: "Successfully rebased and pushed branch 'feature/auth-flow' to origin.",
      },
    ],
    layers: [
      {
        name: "Main Branch (Production)",
        role: "Golden Stable Release Trunk",
        technology: "refs/heads/main",
        details: "Protected branch representing production-ready code. Requires peer reviews and passing CI checks.",
      },
      {
        name: "Feature Branch (Divergent)",
        role: "Isolated Task Development",
        technology: "refs/heads/feature/*",
        details: "Branch created for a specific feature, bugfix, or spike without destabilizing main.",
      },
      {
        name: "Commit Nodes (DAG)",
        role: "Cryptographic History Snapshots",
        technology: "SHA-1 / SHA-256 Tree Objects",
        details: "Immutable records linking to parent commit hashes, author timestamps, and file trees.",
      },
      {
        name: "Merge Head / Pull Request",
        role: "Branch Integration & Reconciliation",
        technology: "3-Way Merge / Fast-Forward",
        details: "Reconciles divergences between feature branch and main trunk, resolving conflicting lines.",
      },
    ],
  },

  // 3. React Virtual DOM & Reconciliation
  "react vdom": {
    title: "React Component Tree & Virtual DOM Reconciliation",
    domain: "Full-Stack Web Developer",
    modelType: "react_vdom",
    modelLabel: "3D Dual-Plane Virtual DOM & Real DOM Diffing",
    modelDescription: "Interactive 3D visualization of the React Virtual DOM component tree, state updates, diffing algorithm, and real DOM paints.",
    summary: "React creates a lightweight in-memory representation of the UI (Virtual DOM) and uses the Fiber reconciliation algorithm to batch and minimize expensive browser DOM mutations.",
    theory: {
      overview: "Manipulating the real browser DOM is slow due to layout reflows and repaints. React optimizes this by maintaining a Virtual DOM tree of plain JavaScript objects. When component state changes, React generates a new Virtual DOM tree, diffs it against the previous tree using a heuristic O(N) algorithm, and commits only the minimal set of changed nodes to the real DOM.",
      howItWorks: [
        "1. Render Phase: React calls component functions to generate a new Virtual DOM (JSX) tree.",
        "2. Diffing Heuristic: Compares element types. If type changed, rebuilds subtree; if type matches, updates attributes.",
        "3. Key Reconciliation: Keys allow React to match children across renders during list reordering.",
        "4. Commit Phase: React Fiber applies the computed patch set to the browser's real DOM in a single flush.",
        "5. Browser Paint: The browser recalculates styles, computes geometry (reflow), and paints pixels to screen.",
      ],
      realWorldUseCases: [
        "High-frequency dashboard tickers (stock prices, sensor telemetry) updating without UI lag.",
        "Complex multi-step forms retaining user focus and scroll positions during asynchronous validation.",
        "Virtualized infinite lists (TanStack Virtual) rendering thousands of items at 60 FPS.",
      ],
      interviewTips: [
        "Why is 'key={index}' bad practice in dynamic lists? (Causes state leaks and re-render glitches when items are inserted or removed).",
        "What is the difference between React 18 Concurrent Rendering and synchronous rendering?",
        "Explain the purpose of React.memo, useMemo, and useCallback in preventing unnecessary re-renders.",
      ],
    },
    codeSnippets: [
      {
        language: "tsx",
        title: "Optimized React Component with State & Memoization",
        code: `import React, { useState, useMemo, useCallback } from "react";

interface Item {
  id: string;
  name: string;
  score: number;
}

export const LeaderboardRow = React.memo(({ item, onSelect }: { item: Item; onSelect: (id: string) => void }) => {
  console.log(\`[Render] Row: \${item.name}\`);
  return (
    <div 
      onClick={() => onSelect(item.id)}
      className="p-3 bg-slate-800 rounded-xl flex justify-between cursor-pointer hover:bg-slate-700"
    >
      <span className="font-bold text-white">{item.name}</span>
      <span className="font-mono text-emerald-400">{item.score} pts</span>
    </div>
  );
});

export function Leaderboard({ items }: { items: Item[] }) {
  const [filterQuery, setFilterQuery] = useState("");

  const filteredItems = useMemo(() => {
    return items.filter(i => i.name.toLowerCase().includes(filterQuery.toLowerCase()));
  }, [items, filterQuery]);

  const handleSelect = useCallback((id: string) => {
    console.log(\`Selected student ID: \${id}\`);
  }, []);

  return (
    <div className="space-y-2">
      <input 
        value={filterQuery} 
        onChange={e => setFilterQuery(e.target.value)} 
        placeholder="Search candidates..."
        className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white"
      />
      {filteredItems.map(item => (
        <LeaderboardRow key={item.id} item={item} onSelect={handleSelect} />
      ))}
    </div>
  );
}`,
        explanation: "Uses React.memo and useCallback so unchanged rows do not re-render when typing in the filter input.",
        output: "Virtual DOM reconciliation skips unchanged rows during re-renders.",
      },
    ],
    layers: [
      {
        name: "Component State & Hooks",
        role: "Reactive Data Trigger",
        technology: "useState, useReducer, Zustand",
        details: "Mutations to state or props schedule a re-render pass on the component and its subtree.",
      },
      {
        name: "Virtual DOM Tree (Fiber)",
        role: "In-Memory Tree Representation",
        technology: "React Fiber Architecture",
        details: "Lightweight JavaScript objects representing DOM nodes, component instances, and props.",
      },
      {
        name: "Diffing & Reconciliation",
        role: "Heuristic O(N) Tree Comparison",
        technology: "Reconciliation Algorithm",
        details: "Calculates the minimal set of DOM operations (create, update, delete, reorder) needed.",
      },
      {
        name: "Browser Real DOM Paint",
        role: "Physical Screen Mutation",
        technology: "DOM API, Style Reflow & Paint",
        details: "Batched mutation of HTML elements, triggering CSS layout recalculation and GPU screen paint.",
      },
    ],
  },

  // 4. Web Architecture & 3-Tier Client Server
  "web architecture": {
    title: "Client-Server & 3-Tier Web Architecture",
    domain: "Full-Stack Web Developer",
    modelType: "full_stack_architecture",
    modelLabel: "3D Full-Stack Architectural Layers",
    modelDescription: "Interactive 3D isometric representation of presentation, application, and persistence tiers with live data packet flow.",
    summary: "Modern web applications separate concerns into presentation (Client Browser), business logic (API Gateway / Backend Server), and state persistence (Database & Cache).",
    theory: {
      overview: "A 3-tier architecture divides an application into three distinct computing layers: the presentation tier (UI), the application tier (data processing & business rules), and the data tier (database storage). This separation provides modularity, independent scalability, and security isolation.",
      howItWorks: [
        "1. Client Browser renders UI components and dispatches asynchronous HTTP/HTTPS REST or GraphQL requests.",
        "2. API Gateway validates JWT authentication tokens, enforces rate limits, and routes requests to appropriate backend services.",
        "3. Backend Application Server executes business rules, queries Redis cache for frequently accessed data, and invokes the database.",
        "4. Database Layer (PostgreSQL / SQLite) executes ACID transactions and returns structured records to be serialized into JSON.",
      ],
      realWorldUseCases: [
        "E-commerce checkout platforms (separating cart frontend, payment processing microservices, and inventory databases).",
        "Social media feeds (caching high-throughput timelines in Redis before hitting primary SQL databases).",
        "SaaS dashboards with role-based access control and isolated tenant data partitions.",
      ],
      interviewTips: [
        "Be ready to explain how stateless JWT tokens enable horizontal scaling across multiple backend servers.",
        "Explain the purpose of connection pooling (e.g. PgBouncer) when hundreds of client requests hit the database.",
        "Know the difference between horizontal scaling (adding more instances) and vertical scaling (adding CPU/RAM).",
      ],
    },
    codeSnippets: [
      {
        language: "typescript",
        title: "Frontend API Client Request (Fetch with Bearer Auth)",
        code: `// Frontend Client Layer (React / Next.js)
export async function fetchUserData(userId: number) {
  const token = sessionStorage.getItem("auth_token") || localStorage.getItem("auth_token");
  const response = await fetch(\`https://api.platform.com/v1/users/\${userId}\`, {
    method: "GET",
    headers: {
      "Content-Type": "application/json",
      "Authorization": \`Bearer \${token}\`,
    },
  });

  if (!response.ok) {
    throw new Error(\`Network response error: \${response.status}\`);
  }
  return await response.json();
}`,
        explanation: "Dispatches an authenticated network request across the internet to the API Gateway.",
        output: '{ "id": 42, "name": "Aarav Sharma", "role": "student" }',
      },
      {
        language: "python",
        title: "Backend Application Controller (FastAPI)",
        code: `from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User

router = APIRouter(prefix="/v1/users", tags=["Users"])

@router.get("/{user_id}", response_model=UserResponse)
def get_user_profile(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested user does not exist in persistence tier."
        )
    return user`,
        explanation: "The Application tier receives the HTTP request, invokes database session dependencies, and verifies records.",
        output: "200 OK: User JSON payload returned.",
      },
    ],
    layers: [
      {
        name: "Presentation Tier (Client)",
        role: "Renders UI & Handles User Interaction",
        technology: "React, Next.js, Tailwind CSS",
        details: "Executes in student browser; dispatches asynchronous network requests and maintains local UI state.",
      },
      {
        name: "API Gateway & Router",
        role: "Traffic Routing & Security Boundary",
        technology: "FastAPI, Nginx, JWT Validation",
        details: "Terminates TLS, validates bearer tokens, enforces CORS policies, and rate-limits abusive clients.",
      },
      {
        name: "Application Server",
        role: "Business Rules & Domain Services",
        technology: "Python 3.13 / Node.js, Pydantic",
        details: "Processes domain logic, curriculum scheduling, AI prompt orchestration, and audit logging.",
      },
      {
        name: "Persistence Tier",
        role: "ACID Relational Storage & Caching",
        technology: "PostgreSQL / SQLite, SQLAlchemy ORM",
        details: "Ensures durability, relational consistency, transaction rollbacks, and indexed query lookups.",
      },
    ],
  },

  // =========================================================================
  // TRACK 2: JAVA DEVELOPER
  // =========================================================================

  // 5. Spring Boot Layered Architecture & Dependency Injection
  "spring boot layers": {
    title: "Java Spring Boot Layered Architecture & IoC",
    domain: "Java Developer",
    modelType: "spring_boot_layers",
    modelLabel: "3D Spring Boot Layered Enterprise Stack",
    modelDescription: "Interactive 3D model of REST Controllers, Injected Service Interfaces, Spring Data JPA Repositories, and Database Entities.",
    summary: "Spring Boot organizes enterprise Java applications into strict horizontal layers with Inversion of Control (IoC) and Dependency Injection (DI).",
    theory: {
      overview: "Spring Boot enforces clean separation of concerns by decoupling components. Requests arrive at the REST Controller layer, which delegates business logic to Service beans managed by the Spring IoC Container. Data persistence is decoupled through Repository interfaces extending JpaRepository, which automatically generate SQL queries at runtime.",
      howItWorks: [
        "1. Client dispatches HTTP request to Spring DispatcherServlet, which routes to a @RestController.",
        "2. @RestController validates DTO request body and invokes the @Service interface.",
        "3. Spring IoC Container injects the Service implementation using constructor injection.",
        "4. @Service runs business transactions (annotated with @Transactional) and queries the @Repository.",
        "5. Spring Data JPA translates method calls (e.g., findByEmail) into SQL executed against the database.",
      ],
      realWorldUseCases: [
        "Core banking transaction engines requiring ACID compliance and rollbacks across distributed ledgers.",
        "University management systems handling concurrent course registrations with pessimistic database locking.",
        "Microservices communicating via Spring Cloud OpenFeign and Eureka Service Discovery.",
      ],
      interviewTips: [
        "Why is Constructor Injection preferred over Field Injection (@Autowired on private fields)? (Enables immutability and easy mock testing).",
        "What is the difference between @Component, @Service, and @Repository in Spring?",
        "Explain how @Transactional manages database rollbacks when RuntimeExceptions occur.",
      ],
    },
    codeSnippets: [
      {
        language: "java",
        title: "Spring Boot REST Controller, Service, and Repository",
        code: `package com.opportunity.academic.student;

import org.springframework.web.bind.annotation.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import jakarta.persistence.*;
import java.util.List;

// 1. Entity Layer
@Entity
@Table(name = "students")
public class Student {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String name;
    private Double readinessScore;
    // Getters and Setters...
}

// 2. Repository Layer (Spring Data JPA)
public interface StudentRepository extends JpaRepository<Student, Long> {
    List<Student> findByReadinessScoreGreaterThan(Double minScore);
}

// 3. Service Layer (Business Logic & Transactions)
@Service
public class StudentService {
    private final StudentRepository repository;

    @Autowired // Constructor Injection
    public StudentService(StudentRepository repository) {
        this.repository = repository;
    }

    @Transactional(readOnly = true)
    public List<Student> getCampusReadyStudents() {
        return repository.findByReadinessScoreGreaterThan(70.0);
    }
}

// 4. Controller Layer (REST Endpoints)
@RestController
@RequestMapping("/api/v1/students")
public class StudentController {
    private final StudentService studentService;

    public StudentController(StudentService studentService) {
        this.studentService = studentService;
    }

    @GetMapping("/campus-ready")
    public List<Student> getCampusReady() {
        return studentService.getCampusReadyStudents();
    }
}`,
        explanation: "Demonstrates complete 4-tier Spring Boot architecture with constructor injection and JPA abstractions.",
        output: "HTTP 200 OK: Returns JSON array of students with readinessScore > 70.0.",
      },
    ],
    layers: [
      {
        name: "REST Controller Tier",
        role: "HTTP Request Parsing & DTO Validation",
        technology: "@RestController, @GetMapping, Jackson",
        details: "Maps incoming HTTP requests, enforces security roles, validates request bodies, and serializes responses.",
      },
      {
        name: "Service & Business Logic Tier",
        role: "Transaction Coordination & Rules",
        technology: "@Service, @Transactional, Spring IoC",
        details: "Executes business domain logic, transactional integrity, and external microservice coordination.",
      },
      {
        name: "Spring Data JPA Repository",
        role: "ORM & Persistence Abstraction",
        technology: "@Repository, Hibernate, Criteria API",
        details: "Converts high-level Java method calls into optimized SQL queries with connection pooling.",
      },
      {
        name: "Database Entity & Storage",
        role: "Relational Mapping & ACID State",
        technology: "@Entity, PostgreSQL / MySQL",
        details: "Represents database table schemas, foreign key relationships, indexes, and primary keys.",
      },
    ],
  },

  // 6. JVM Memory Architecture & Garbage Collection
  "jvm memory gc": {
    title: "JVM Runtime Memory Model & Garbage Collection",
    domain: "Java Developer",
    modelType: "jvm_memory_gc",
    modelLabel: "3D JVM Heap Spaces & GC Sweep Mechanics",
    modelDescription: "Interactive 3D model of Eden Space, Survivor Spaces (S0/S1), Old Generation, Metaspace, and the G1 Garbage Collector.",
    summary: "The Java Virtual Machine organizes memory into Generational spaces (Young vs. Old) based on the Weak Generational Hypothesis to maximize GC efficiency.",
    theory: {
      overview: "Most objects in Java die young. The JVM leverages this through Generational Garbage Collection: newly instantiated objects land in the Eden Space. Surviving objects migrate to Survivor Spaces (S0, S1) across Minor GC passes. Objects that endure multiple collection cycles are promoted to the Tenured/Old Generation, which is reclaimed during Major/Full GC.",
      howItWorks: [
        "1. Eden Space: Fast bump-the-pointer allocation for new objects. When full, a Minor GC triggers.",
        "2. Survivor Spaces (S0 & S1): Live objects in Eden are copied to one survivor space. The other remains empty.",
        "3. Tenured Generation: Objects that survive past a tenure threshold (e.g., 15 GC cycles) are promoted to Old Gen.",
        "4. Metaspace: Off-heap memory storing class metadata, method bytecode, and static constant pools.",
        "5. Garbage Collectors: Serial, Parallel, G1 (Garbage-First), and ZGC provide different latency and throughput trade-offs.",
      ],
      realWorldUseCases: [
        "Tuning JVM flags (-Xms4g -Xmx4g -XX:+UseG1GC) for low-latency fintech microservices.",
        "Diagnosing memory leaks caused by unclosed ThreadLocal variables or static collection references.",
        "Analyzing heap dumps with Eclipse MAT or VisualVM during OutOfMemoryError incidents.",
      ],
      interviewTips: [
        "What is the difference between Minor GC, Major GC, and Full GC?",
        "Explain the Weak Generational Hypothesis in JVM design.",
        "Why was PermGen replaced by Metaspace in Java 8? (Metaspace uses native memory, preventing PermGen OutOfMemoryErrors).",
      ],
    },
    codeSnippets: [
      {
        language: "java",
        title: "JVM Memory Allocation & GC Monitoring",
        code: `package com.opportunity.memory;

import java.lang.management.ManagementFactory;
import java.lang.management.MemoryMXBean;
import java.lang.management.MemoryUsage;

public class JvmMemoryDemo {
    public static void main(String[] args) {
        MemoryMXBean memoryBean = ManagementFactory.getMemoryMXBean();
        MemoryUsage heapUsage = memoryBean.getHeapMemoryUsage();

        System.out.println("=== JVM Initial Heap Memory ===");
        System.out.printf("Init: %d MB\\n", heapUsage.getInit() / (1024 * 1024));
        System.out.printf("Max: %d MB\\n", heapUsage.getMax() / (1024 * 1024));
        System.out.printf("Used: %d MB\\n", heapUsage.getUsed() / (1024 * 1024));

        // Allocate transient objects to simulate Eden space allocation
        System.out.println("\\nAllocating 100,000 transient string objects...");
        for (int i = 0; i < 100_000; i++) {
            String temp = "Placement-Candidate-Session-" + i;
        }

        // Check memory after allocation
        MemoryUsage afterUsage = memoryBean.getHeapMemoryUsage();
        System.out.printf("Heap Used After Allocation: %d MB\\n", afterUsage.getUsed() / (1024 * 1024));
    }
}`,
        explanation: "Inspects live JVM heap usage programmatically and demonstrates transient allocation in Eden space.",
        output: "=== JVM Initial Heap Memory ===\nInit: 256 MB\nMax: 4096 MB\nUsed: 14 MB",
      },
    ],
    layers: [
      {
        name: "Eden Space (Young Gen)",
        role: "New Object Allocation",
        technology: "JVM Young Generation",
        details: "High-throughput memory where all new objects are initially allocated. Cleaned frequently via Minor GC.",
      },
      {
        name: "Survivor Spaces (S0 / S1)",
        role: "Transient Aging Zone",
        technology: "FromSpace & ToSpace",
        details: "Holds objects that survived Eden GC passes. Objects alternate between S0 and S1 with incrementing age bits.",
      },
      {
        name: "Tenured / Old Generation",
        role: "Long-Lived Object Storage",
        technology: "JVM Old Gen, G1 Collector",
        details: "Houses long-lived singletons, application caches, and pool managers. Collected via Major/Full GC.",
      },
      {
        name: "Metaspace (Native RAM)",
        role: "Class Metadata & Bytecode",
        technology: "Native OS Memory",
        details: "Stores JVM class loaders, static references, and method bytecode outside the managed Java heap.",
      },
    ],
  },

  // =========================================================================
  // TRACK 3: PYTHON DEVELOPER
  // =========================================================================

  // 7. Python Asyncio, Event Loop & The GIL
  "python asyncio gil": {
    title: "Python Asyncio Event Loop & The GIL",
    domain: "Python Developer",
    modelType: "python_asyncio_gil",
    modelLabel: "3D Python Event Loop & GIL Thread Scheduler",
    modelDescription: "Interactive 3D visualization of the Python single-threaded Event Loop, coroutine task queue, and Global Interpreter Lock (GIL).",
    summary: "Python achieves high-concurrency I/O using cooperative multitasking via Asyncio, while the Global Interpreter Lock (GIL) restricts CPU-bound execution to one thread at a time.",
    theory: {
      overview: "CPython utilizes a Global Interpreter Lock (GIL) to protect reference-counted memory management from race conditions. For I/O-bound tasks (network requests, database queries), Asyncio provides non-blocking cooperative concurrency where coroutines yield control via 'await'. For CPU-bound workloads, developers must use multiprocessing to bypass the GIL across CPU cores.",
      howItWorks: [
        "1. Coroutines: Functions defined with 'async def' return awaitable generator-like coroutine objects.",
        "2. Event Loop: A continuous loop that schedules and executes ready tasks, polling OS epoll/kqueue descriptors.",
        "3. Await Yield: When a task hits 'await asyncio.sleep()' or an HTTP fetch, it yields execution back to the loop.",
        "4. GIL Mechanism: CPython allows only one OS thread to hold the interpreter lock and execute Python bytecode at once.",
        "5. Multiprocessing: Spawns independent Python processes with their own GIL and memory spaces.",
      ],
      realWorldUseCases: [
        "High-throughput FastAPI microservices serving thousands of concurrent WebSocket connections.",
        "Asynchronous web scrapers fetching data from hundreds of endpoints simultaneously without thread overhead.",
        "Parallel data processing using multiprocessing.Pool or Celery task workers for machine learning inference.",
      ],
      interviewTips: [
        "Explain when to use Asyncio (I/O bound) vs. Multithreading (I/O bound legacy) vs. Multiprocessing (CPU bound).",
        "What happens when you run a blocking synchronous operation (like time.sleep or heavy computation) inside an async function?",
        "How does Python 3.13 free-threading (PEP 703) remove the GIL?",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "Asynchronous Concurrency with Asyncio vs Multiprocessing",
        code: `import asyncio
import time
from multiprocessing import Pool

# 1. I/O-Bound Asyncio Concurrency (Yields control to event loop)
async def fetch_candidate_profile(candidate_id: int):
    print(f"-> Fetching profile {candidate_id}...")
    await asyncio.sleep(0.5)  # Simulates async database / network latency
    print(f"<- Received profile {candidate_id}")
    return {"id": candidate_id, "status": "active"}

async def run_async_batch():
    tasks = [fetch_candidate_profile(i) for i in range(1, 5)]
    # Executes all 4 requests concurrently in 0.5s instead of 2.0s
    results = await asyncio.gather(*tasks)
    return results

# 2. CPU-Bound Multiprocessing (Bypasses GIL across CPU cores)
def compute_hash_work(n: int) -> int:
    return sum(i * i for i in range(n))

if __name__ == "__main__":
    start = time.perf_counter()
    asyncio.run(run_async_batch())
    print(f"Async batch completed in: {time.perf_counter() - start:.2f}s")

    with Pool(processes=4) as pool:
        cpu_results = pool.map(compute_hash_work, [1_000_000, 2_000_000])
    print(f"CPU Parallel Work Results: {len(cpu_results)} batches computed.")`,
        explanation: "Shows async cooperative yielding for network tasks and multi-core process pools for CPU work.",
        output: "Async batch completed in: 0.51s\nCPU Parallel Work Results: 2 batches computed.",
      },
    ],
    layers: [
      {
        name: "Async Coroutine Task Queue",
        role: "Awaitable Task Ingestion",
        technology: "asyncio.Task, Future",
        details: "Maintains lists of pending, running, and scheduled coroutines ready for execution.",
      },
      {
        name: "Asyncio Event Loop",
        role: "Single-Threaded Task Multiplexing",
        technology: "select / epoll / kqueue",
        details: "Polls OS I/O events, resumes yielded coroutines, and manages timeouts with zero thread context switches.",
      },
      {
        name: "CPython Interpreter Core",
        role: "Bytecode Execution Engine",
        technology: "Python 3.13 Bytecode VM",
        details: "Evaluates Python opcodes, allocates reference-counted objects, and evaluates control flows.",
      },
      {
        name: "Global Interpreter Lock (GIL)",
        role: "Thread Safety Synchronization",
        technology: "POSIX Mutex / Win32 Lock",
        details: "Enforces single-thread execution of Python bytecode to prevent memory corruption in CPython.",
      },
    ],
  },

  // 8. Execution Memory: Stack vs. Heap
  "memory management": {
    title: "Runtime Execution Memory (Stack vs. Heap)",
    domain: "Core Programming & Data Structures",
    modelType: "memory_stack_heap",
    modelLabel: "3D Stack Frames & Managed Heap Allocation",
    modelDescription: "Visualizes stack call frames, local primitive variables, references, and dynamically allocated heap objects in 3D.",
    summary: "Operating systems allocate memory into fast, sequential Stack frames for local scope and flexible dynamic Heap memory for objects and long-lived data.",
    theory: {
      overview: "When a program executes, RAM is partitioned into text, data, stack, and heap. The Stack operates on a strict Last-In-First-Out (LIFO) discipline: entering a function pushes a stack frame; returning pops it. The Heap provides arbitrary-lifetime memory allocated at runtime via dynamic allocators or garbage collectors.",
      howItWorks: [
        "1. Stack frames hold local primitive variables, return addresses, and pointer addresses.",
        "2. Heap allocations store objects, arrays, and complex data structures whose sizes or lifetimes are determined at runtime.",
        "3. Pointers/references stored on the Stack hold memory addresses (e.g., 0x7FFE...) pointing to heap memory blocks.",
        "4. When a function returns, its stack frame is instantly freed (O(1)). Heap memory must be reclaimed via GC or manual deallocation.",
      ],
      realWorldUseCases: [
        "High-performance low-latency game engines where heap allocations cause unpredictable GC pause spikes.",
        "Recursion safety: preventing 'StackOverflowError' by converting deep recursion into heap-allocated iterations.",
        "Memory leak diagnosis: tracking abandoned heap references that prevent garbage collection cycles.",
      ],
      interviewTips: [
        "Know the difference between Pass-by-Value vs. Pass-by-Reference in Python, Java, and C++.",
        "Explain memory fragmentation: how allocating and freeing varied heap sizes creates unusable memory gaps.",
        "Describe what happens during a Stack Overflow vs. an OutOfMemoryError.",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "Stack Variables vs Heap References in Python",
        code: `# Demonstration of Stack References pointing to Heap Objects
def calculate_metrics(base_score: int):
    multiplier = 2
    scores_list = [10, 20, 30]
    scores_list.append(base_score * multiplier)
    return scores_list

result = calculate_metrics(25)
print(f"Memory address of heap object: {hex(id(result))}")
print(f"Computed output: {result}")`,
        explanation: "Illustrates how local primitives remain on the function stack while data collections reside in heap space.",
        output: "Memory address: 0x7f9a2b40\nComputed output: [10, 20, 30, 50]",
      },
    ],
    layers: [
      {
        name: "Stack Frame (LIFO)",
        role: "Fast, Sequential Local Scope",
        technology: "CPU Stack Pointer (RSP), Call Frames",
        details: "Automatically allocated and reclaimed with zero fragmentation. Holds primitive variables and return pointers.",
      },
      {
        name: "Pointer Reference Bridge",
        role: "64-bit Virtual Memory Address Links",
        technology: "Memory Addresses (e.g. 0x004F)",
        details: "Binds the local stack variable to the physical or virtual heap memory block.",
      },
      {
        name: "Dynamic Heap Space",
        role: "Arbitrary-Lifetime Object Storage",
        technology: "Runtime Allocator / Garbage Collector",
        details: "Houses objects, dynamic arrays, closures, and long-lived shared data structures across threads.",
      },
    ],
  },

  // =========================================================================
  // TRACK 4: DATA STRUCTURES & ALGORITHMS (DSA)
  // =========================================================================

  // 9. Binary Search Trees & Heaps
  "binary tree": {
    title: "Hierarchical Binary Search Trees (BST) & Heaps",
    domain: "Data Structures & Algorithms",
    modelType: "binary_tree",
    modelLabel: "3D Hierarchical Binary Search Tree",
    modelDescription: "Interactive 3D tree nodes displaying root, left/right pointers, depth levels, and search traversal paths.",
    summary: "Binary Search Trees organize items hierarchically, ensuring left descendants are smaller and right descendants are larger for logarithmic O(log N) searches.",
    theory: {
      overview: "A Binary Search Tree (BST) is a hierarchical node-based data structure where each node has at most two children. The BST invariant mandates that every key in the left subtree is less than the parent key, and every key in the right subtree is greater. This property underpins database indexes, routing tables, and priority systems.",
      howItWorks: [
        "1. Search begins at Root node. Target value is compared to current node key.",
        "2. If target < key, navigate to left child; if target > key, navigate to right child.",
        "3. Halves the remaining search space on each comparison in a balanced tree, achieving O(log N) time.",
        "4. Traversal orders: In-Order (sorted order), Pre-Order (serialization), and Post-Order (memory cleanup/deletion).",
      ],
      realWorldUseCases: [
        "Database B-Tree and B+Tree indexing engines in PostgreSQL, MySQL, and SQLite.",
        "Autocomplete and prefix search indexes in text processing systems.",
        "Spatial partitioning trees (Octrees/BSP) in 3D graphics rendering and collision detection.",
      ],
      interviewTips: [
        "Explain tree balance: a degenerate unbalanced tree degrades to an O(N) linked list.",
        "Know self-balancing mechanisms: AVL trees (strict balance factor) vs. Red-Black trees (color rules).",
        "Be able to implement tree traversal iteratively using an explicit Stack to avoid recursion overhead.",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "Binary Search Tree Implementation & Search",
        code: `class TreeNode:
    def __init__(self, val: int):
        self.val = val
        self.left = None
        self.right = None

class BinarySearchTree:
    def __init__(self):
        self.root = None

    def insert(self, val: int):
        if not self.root:
            self.root = TreeNode(val)
            return
        curr = self.root
        while True:
            if val < curr.val:
                if not curr.left:
                    curr.left = TreeNode(val)
                    break
                curr = curr.left
            else:
                if not curr.right:
                    curr.right = TreeNode(val)
                    break
                curr = curr.right

    def search(self, val: int) -> bool:
        curr = self.root
        while curr:
            if curr.val == val:
                return True
            curr = curr.left if val < curr.val else curr.right
        return False

# Usage
bst = BinarySearchTree()
for num in [50, 30, 70, 20, 40, 60, 80]:
    bst.insert(num)

print(f"Search 40 in BST: {bst.search(40)}")  # True
print(f"Search 99 in BST: {bst.search(99)}")  # False`,
        explanation: "Builds a balanced hierarchy and searches in O(log N) operations.",
        output: "Search 40 in BST: True\nSearch 99 in BST: False",
      },
    ],
    layers: [
      {
        name: "Root Node (Depth 0)",
        role: "Primary Tree Entry Point",
        technology: "Key: 50 (Median anchor)",
        details: "The single entry point through which all traversal, insertion, and lookup algorithms originate.",
      },
      {
        name: "Left & Right Subtrees (Depth 1)",
        role: "Logarithmic Search Partitioning",
        technology: "Keys: Left=30, Right=70",
        details: "Partitions the dataset into mutually exclusive subsets, enabling binary search efficiency.",
      },
      {
        name: "Leaf Nodes (Depth 2)",
        role: "Terminal Data Nodes",
        technology: "Keys: 20, 40, 60, 80",
        details: "Subtree endpoints containing null child pointers, terminating traversal recursion.",
      },
    ],
  },

  // 10. Graphs & Dijkstra's Shortest Path
  "graph network": {
    title: "Graph Data Structures & Dijkstra's Algorithm",
    domain: "Data Structures & Algorithms",
    modelType: "graph_network",
    modelLabel: "3D Weighted Graph Network & Shortest Path",
    modelDescription: "Interactive 3D network with vertices, weighted edges, traversal frontiers, and glowing Dijkstra shortest path routes.",
    summary: "Graphs represent pairwise relationships between discrete entities, enabling pathfinding, cycle detection, and topological dependency ordering.",
    theory: {
      overview: "A Graph G = (V, E) consists of a set of vertices (nodes) and edges (connections). Graphs can be directed/undirected, cyclic/acyclic, and weighted/unweighted. Dijkstra's Algorithm finds the shortest path between a source node and all other nodes in a non-negative weighted graph in O((V + E) log V) time using a Min-Heap priority queue.",
      howItWorks: [
        "1. Initialize distances from start node to all vertices as infinity (inf), except start node = 0.",
        "2. Push (distance=0, start_node) to a Min-Heap priority queue.",
        "3. Pop vertex with smallest distance. If distance exceeds recorded distance, skip (stale entry).",
        "4. Relax all outgoing neighbors: if dist[u] + weight(u, v) < dist[v], update dist[v] and push to heap.",
        "5. Repeat until heap is empty. Trace predecessors to reconstruct optimal path.",
      ],
      realWorldUseCases: [
        "GPS navigation and route planning (Google Maps, OpenStreetMap).",
        "Network packet routing protocols (OSPF - Open Shortest Path First).",
        "Social network friend recommendations and LinkedIn degree-of-connection paths.",
      ],
      interviewTips: [
        "Why does Dijkstra fail on negative edge weights? (Greedy choice property is violated; use Bellman-Ford instead).",
        "Compare BFS (unweighted shortest path in O(V + E)) with Dijkstra (weighted shortest path).",
        "What data structure is used to detect cycles in an undirected graph? (Union-Find / Disjoint Set or DFS with visited states).",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "Dijkstra's Shortest Path Algorithm (Heapq)",
        code: `import heapq

def dijkstra(graph: dict, start: str) -> dict:
    distances = {node: float('inf') for node in graph}
    distances[start] = 0
    pq = [(0, start)]  # (cost, node)

    while pq:
        curr_dist, curr_node = heapq.heappop(pq)
        if curr_dist > distances[curr_node]:
            continue

        for neighbor, weight in graph[curr_node]:
            distance = curr_dist + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(pq, (distance, neighbor))

    return distances

network = {
    'A': [('B', 4), ('C', 2)],
    'B': [('A', 4), ('C', 1), ('D', 5)],
    'C': [('A', 2), ('B', 1), ('D', 8), ('E', 10)],
    'D': [('B', 5), ('C', 8), ('E', 2)],
    'E': [('C', 10), ('D', 2)]
}

shortest_paths = dijkstra(network, 'A')
print("Shortest distances from A:")
for node, cost in sorted(shortest_paths.items()):
    print(f"Node {node}: {cost} units")`,
        explanation: "Uses a min-heap to greedily expand the closest frontier node in O((V + E) log V) time.",
        output: "Shortest distances from A:\nNode A: 0 units\nNode B: 3 units\nNode C: 2 units\nNode D: 8 units\nNode E: 10 units",
      },
    ],
    layers: [
      {
        name: "Graph Vertices (Nodes)",
        role: "Discrete Entity Identifiers",
        technology: "Nodes A, B, C, D, E",
        details: "Represents network routers, geographic cities, or dependency tasks in the system.",
      },
      {
        name: "Weighted Edges",
        role: "Connection Latency / Distance",
        technology: "Adjacency List with Weights",
        details: "Directed or undirected connections carrying numeric costs such as kilometers or milliseconds.",
      },
      {
        name: "Traversal Frontier (Min-Heap)",
        role: "Greedy Priority Scheduler",
        technology: "heapq / Priority Queue",
        details: "Maintains unvisited nodes sorted by current minimal distance from source.",
      },
      {
        name: "Optimal Path Overlay",
        role: "Computed Shortest Route",
        technology: "Predecessor Array Reconstruction",
        details: "Highlights the lowest-cost path traversed from source vertex to destination.",
      },
    ],
  },

  // 11. Dynamic Programming & 2D Memoization
  "dynamic programming": {
    title: "Dynamic Programming & 2D Memoization Grid",
    domain: "Data Structures & Algorithms",
    modelType: "dynamic_programming",
    modelLabel: "3D DP State Transition Matrix",
    modelDescription: "Interactive 3D 2D Grid showing base cases, subproblem dependency lookups, state transitions, and optimal paths.",
    summary: "Dynamic Programming breaks complex optimization problems into overlapping subproblems, memoizing intermediate answers to reduce exponential O(2^N) time to polynomial O(N*W).",
    theory: {
      overview: "Two key characteristics define DP problems: Optimal Substructure and Overlapping Subproblems. Approaches include Top-Down with Memoization and Bottom-Up with Tabulation. The 2D table structures states systematically.",
      howItWorks: [
        "1. State Definition: Define dp[i][w] as maximum value achievable with first i items and capacity w.",
        "2. Base Cases: Initialize dp[0][w] = 0 and dp[i][0] = 0.",
        "3. Transition Formula: dp[i][w] = max(dp[i-1][w], val[i-1] + dp[i-1][w - wt[i-1]]).",
        "4. Subproblem Dependency: Current cell depends on cells in the row directly above it.",
        "5. Space Optimization: Can reduce 2D table O(N*W) to a single 1D array O(W) traversed backwards.",
      ],
      realWorldUseCases: [
        "DNA sequence alignment (Needleman-Wunsch algorithm) in bioinformatics.",
        "Resource allocation and budget optimization in cloud computing infrastructure.",
        "Diff tools and version control (Longest Common Subsequence - LCS).",
      ],
      interviewTips: [
        "Explain when to use Top-Down vs. Bottom-Up.",
        "Why must the 1D space-optimized Knapsack traverse capacity backwards? (To avoid reusing the same item multiple times).",
        "Identify standard DP patterns: 0/1 Knapsack, Unbounded Knapsack, Longest Common Subsequence.",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "0/1 Knapsack: 2D Tabulation & Space-Optimized 1D",
        code: `def knapsack_01_tabulation(weights: list[int], values: list[int], capacity: int) -> int:
    n = len(weights)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w_curr = weights[i - 1]
        v_curr = values[i - 1]
        for w in range(1, capacity + 1):
            if w_curr <= w:
                dp[i][w] = max(dp[i - 1][w], v_curr + dp[i - 1][w - w_curr])
            else:
                dp[i][w] = dp[i - 1][w]

    return dp[n][capacity]

w = [2, 3, 4, 5]
v = [3, 4, 5, 8]
cap = 8
print(f"Max Knapsack Value (2D): {knapsack_01_tabulation(w, v, cap)}")`,
        explanation: "Constructs 2D state table and tracks subproblem dependencies.",
        output: "Max Knapsack Value (2D): 12",
      },
    ],
    layers: [
      {
        name: "Base Case Boundary",
        role: "Trivial Subproblem Initialization",
        technology: "dp[0][w] = 0, dp[i][0] = 0",
        details: "Row 0 and Column 0 representing zero items or zero knapsack capacity.",
      },
      {
        name: "Previous State Dependency",
        role: "Subproblem Cache Lookup",
        technology: "dp[i-1][w] & dp[i-1][w - wt]",
        details: "Values retrieved in O(1) from prior subproblems without redundant re-evaluation.",
      },
      {
        name: "Active Computation Cell",
        role: "Bellman Optimality Decision",
        technology: "max(exclude, include)",
        details: "The currently executing state comparison determining optimal choice.",
      },
      {
        name: "Optimal Target Coordinate",
        role: "Global Maximum Solution",
        technology: "dp[N][Capacity]",
        details: "The final computed cell containing the globally optimal answer.",
      },
    ],
  },

  // =========================================================================
  // TRACK 5: DATA ANALYST
  // =========================================================================

  // 12. SQL Relational Joins & Set Operations
  "sql joins": {
    title: "SQL Relational Joins & Set Operation Planes",
    domain: "Data Analyst",
    modelType: "sql_relational_joins",
    modelLabel: "3D Relational Table Join Engine",
    modelDescription: "Interactive 3D model of Left and Right database tables, foreign key bridges, and INNER/LEFT/RIGHT join intersection planes.",
    summary: "Relational database joins combine columns from one or more tables based on a related primary/foreign key predicate.",
    theory: {
      overview: "SQL joins implement relational algebra operators. An INNER JOIN returns records with matching keys in both tables. A LEFT JOIN returns all records from the left table and matched records from the right (filling unmatched right columns with NULL). Window Functions and Common Table Expressions (CTEs) build upon joined sets for advanced analytics.",
      howItWorks: [
        "1. Hash Join / Nested Loop: Database optimizer selects execution strategy based on table cardinality and indexes.",
        "2. Predicate Evaluation: Evaluates the ON clause (e.g. students.id = enrollments.student_id).",
        "3. Projection: Columns from matching tuple pairs are synthesized into the result set.",
        "4. Null Extension: For outer joins, unmatched rows are padded with NULL fields.",
        "5. Windowing: Analyzes partitions across the joined stream (e.g., ROW_NUMBER, RANK, DENSE_RANK).",
      ],
      realWorldUseCases: [
        "Generating student placement transcripts by joining students, diagnostic tests, and company interview records.",
        "Calculating monthly recurring revenue (MRR) retention by joining customer signups with payment ledger tables.",
        "Identifying churned users using LEFT JOIN with a 'WHERE right_table.id IS NULL' anti-join pattern.",
      ],
      interviewTips: [
        "Explain the difference between WHERE and HAVING clauses in an aggregated SQL query.",
        "What is the difference between RANK(), DENSE_RANK(), and ROW_NUMBER() in SQL window functions?",
        "When would a database engine pick a Hash Join over a Nested Loop Join?",
      ],
    },
    codeSnippets: [
      {
        language: "sql",
        title: "Advanced SQL: CTE, LEFT JOIN & Window Functions",
        code: `WITH StudentMetrics AS (
    SELECT 
        s.id AS student_id,
        s.name AS student_name,
        s.college_id,
        c.name AS college_name,
        COUNT(p.id) AS total_plans,
        COALESCE(AVG(ps.diagnostic_score), 0) AS avg_diagnostic_score
    FROM students s
    INNER JOIN colleges c ON s.college_id = c.id
    LEFT JOIN plans p ON s.id = p.user_id
    LEFT JOIN diagnostic_tests ps ON s.id = ps.user_id
    GROUP BY s.id, s.name, s.college_id, c.name
)
SELECT 
    student_id,
    student_name,
    college_name,
    avg_diagnostic_score,
    DENSE_RANK() OVER (
        PARTITION BY college_id 
        ORDER BY avg_diagnostic_score DESC
    ) AS college_rank
FROM StudentMetrics
ORDER BY college_name, college_rank;`,
        explanation: "Combines CTE, multiple relational joins, and a partitioned window ranking function.",
        output: "student_id | student_name | college_name | avg_score | college_rank\n101        | Priya Sharma | Apex Tech    | 88.5      | 1\n104        | Rohan Verma  | Apex Tech    | 81.0      | 2",
      },
    ],
    layers: [
      {
        name: "Left Table (Primary)",
        role: "Source Entity Dataset",
        technology: "students (PK: id)",
        details: "The base relation from which records originate. Always fully preserved in LEFT JOIN.",
      },
      {
        name: "Foreign Key Match Bridge",
        role: "Join Predicate Evaluation",
        technology: "ON s.id = e.student_id",
        details: "Binds primary key to foreign key reference, verified via B-tree index lookups.",
      },
      {
        name: "Join Operator Plane",
        role: "Set Intersection & Null Padding",
        technology: "INNER / LEFT / OUTER Logic",
        details: "Merges matching columns and generates NULL values for non-matching outer records.",
      },
      {
        name: "Aggregated Result Projection",
        role: "Windowed & Filtered Output",
        technology: "Window Functions & CTEs",
        details: "Final materialized result set with computed analytics metrics and college ranks.",
      },
    ],
  },

  // 13. Data Analytics OLAP Cube & Funnel Analysis
  "data analytics cube": {
    title: "Multi-Dimensional OLAP Cube & Funnel Analytics",
    domain: "Data Analyst",
    modelType: "data_analytics_cube",
    modelLabel: "3D OLAP Cube & Conversion Funnel",
    modelDescription: "Interactive 3D multi-dimensional data cube (Time × Geography × Course) with slice/dice planes and a 4-tier conversion funnel.",
    summary: "OLAP cubes enable multi-dimensional analytical queries across business dimensions, while Funnel models trace conversion efficiency through stages.",
    theory: {
      overview: "Transactional databases (OLTP) optimize for single-row writes, whereas Analytical systems (OLAP) organize data into multi-dimensional hypercubes. Slicing isolates a single dimension slice (e.g. Q3 2026); Dicing creates a sub-cube across multiple dimensions. Funnel analytics measure candidate progression through milestone drop-offs.",
      howItWorks: [
        "1. Dimension Axes: Define categorical perspectives (Time, Campus, Target Role, Milestone).",
        "2. Fact Table Measures: Numerical metrics evaluated at intersections (Candidates, Pass Rate, Avg Score).",
        "3. Slicing & Dicing: Filtering along dimension boundaries to isolate cohort subsets.",
        "4. Drill-Down & Roll-Up: Navigating between high-level summaries and granular detail.",
        "5. Conversion Funnel: Tracking conversion rates across stages (Onboarding -> Checkpoint 1 -> Checkpoint 2 -> Campus Placed).",
      ],
      realWorldUseCases: [
        "Executive Dean dashboard tracking placement percentages across 10 engineering departments.",
        "Marketing attribution funnels analyzing cost per acquisition from LinkedIn campaigns.",
        "E-commerce cohort retention analysis measuring 30-day repeat purchase rates.",
      ],
      interviewTips: [
        "What is the difference between Star Schema (denormalized dimensions) and Snowflake Schema (normalized dimensions)?",
        "How do you handle Slowly Changing Dimensions (SCD Type 1 vs Type 2)?",
        "Explain the formula for calculating stage-to-stage funnel conversion vs. overall conversion.",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "Multi-Dimensional Pivot & Funnel Calculation (Pandas)",
        code: `import pandas as pd

data = {
    "student_id": range(1, 11),
    "college": ["Apex", "Apex", "City", "City", "Apex", "City", "Apex", "City", "Apex", "City"],
    "registered": [True] * 10,
    "completed_diagnostic": [True, True, True, True, True, False, True, True, False, True],
    "passed_checkpoint_1": [True, True, True, False, True, False, False, True, False, False],
    "interview_placed": [True, True, False, False, True, False, False, False, False, False]
}

df = pd.DataFrame(data)

# 1. Multi-Dimensional Aggregation
college_cube = df.groupby("college").agg({
    "registered": "sum",
    "completed_diagnostic": "sum",
    "passed_checkpoint_1": "sum",
    "interview_placed": "sum"
})

# 2. Compute Conversion Funnel Stages
funnel_stages = ["registered", "completed_diagnostic", "passed_checkpoint_1", "interview_placed"]
total_counts = [df[stage].sum() for stage in funnel_stages]

print("=== 4-STAGE PLACEMENT CONVERSION FUNNEL ===")
for i, stage in enumerate(funnel_stages):
    count = total_counts[i]
    pct = (count / total_counts[0]) * 100
    print(f"{stage.upper():20}: {count:2} students ({pct:5.1f}%)")`,
        explanation: "Calculates multi-dimensional aggregations and traces sequential candidate conversion drop-offs.",
        output: "=== 4-STAGE PLACEMENT CONVERSION FUNNEL ===\nREGISTERED          : 10 students (100.0%)\nCOMPLETED_DIAGNOSTIC:  8 students ( 80.0%)\nPASSED_CHECKPOINT_1 :  5 students ( 50.0%)\nINTERVIEW_PLACED    :  3 students ( 30.0%)",
      },
    ],
    layers: [
      {
        name: "Dimension Hyper-Axes",
        role: "Categorical Business Boundaries",
        technology: "Time × College × Domain",
        details: "Orthogonal axes structuring data into multi-dimensional coordinate spaces.",
      },
      {
        name: "Fact Measure Aggregator",
        role: "Numerical Metric Calculation",
        technology: "SUM, AVG, COUNT, STDDEV",
        details: "Aggregates quantitative measures at the intersection of dimension coordinates.",
      },
      {
        name: "Slice & Dice Filter Plane",
        role: "Sub-Cube Partitioning",
        technology: "Boolean Dimension Slices",
        details: "Cuts across specific coordinates (e.g. college = 'Apex') for focused analysis.",
      },
      {
        name: "Funnel Conversion Stage",
        role: "Sequential Pipeline Drop-Off",
        technology: "Stage Conversion Rates",
        details: "Measures progressive attrition as students advance from enrollment to campus hire.",
      },
    ],
  },

  // =========================================================================
  // TRACK 6: AI / MACHINE LEARNING
  // =========================================================================

  // 14. Deep Neural Networks & Transformer Attention
  "neural networks ai": {
    title: "Deep Neural Networks & Transformer Attention",
    domain: "AI / Machine Learning",
    modelType: "neural_network_ai",
    modelLabel: "3D Deep Neural Net & Multi-Head Attention",
    modelDescription: "Interactive 3D representation of Input Layers, Hidden Dense/Conv Layers, Activation Neurons, and Transformer Self-Attention matrices.",
    summary: "Deep Neural Networks learn hierarchical representations through stacked layers of parameterized matrix transformations, activated by non-linear functions and scaled dot-product attention.",
    theory: {
      overview: "Neural networks approximate complex non-linear functions. Feedforward layers compute z = Wx + b, followed by an activation function (ReLU, GELU). In modern architectures, Transformers replace recurrent loops with Self-Attention: Attention(Q, K, V) = softmax(QK^T / sqrt(d_k)) * V, computing direct contextual associations between all tokens in parallel.",
      howItWorks: [
        "1. Input Layer: Ingests normalized numerical features or token embedding vectors.",
        "2. Forward Pass: Computes linear dot products and applies non-linear activations layer by layer.",
        "3. Multi-Head Attention: Computes Query, Key, and Value projections to model contextual token relationships.",
        "4. Loss Function: Evaluates prediction error (Cross-Entropy, Mean Squared Error) against ground truth.",
        "5. Backpropagation: Computes gradients via chain rule and updates weights using AdamW optimizer.",
      ],
      realWorldUseCases: [
        "Large Language Models (GPT, Gemini, Claude) generating text via causal multi-head self-attention.",
        "Computer Vision: Convolutional networks and Vision Transformers (ViT) diagnosing medical X-rays.",
        "Recommendation systems predicting student next-best learning topics using embedding dot-products.",
      ],
      interviewTips: [
        "Explain the Vanishing / Exploding Gradient problem and how Residual Connections (ResNets) solve it.",
        "Why do we divide by sqrt(d_k) in Scaled Dot-Product Attention? (Prevents softmax from saturating into regions with tiny gradients).",
        "Compare Batch Normalization with Layer Normalization (LayerNorm is sequence-length independent and preferred in Transformers).",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "PyTorch Multi-Head Self-Attention & Classifier",
        code: `import torch
import torch.nn as nn
import torch.nn.functional as F

class TransformerAttentionBlock(nn.Module):
    def __init__(self, d_model: int = 64, n_heads: int = 4):
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads

        self.q_proj = nn.Linear(d_model, d_model)
        self.k_proj = nn.Linear(d_model, d_model)
        self.v_proj = nn.Linear(d_model, d_model)
        self.out_proj = nn.Linear(d_model, d_model)
        self.norm = nn.LayerNorm(d_model)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        Q = self.q_proj(x)
        K = self.k_proj(x)
        V = self.v_proj(x)

        scores = torch.matmul(Q, K.transpose(-2, -1)) / (self.head_dim ** 0.5)
        attention_weights = F.softmax(scores, dim=-1)
        attended = torch.matmul(attention_weights, V)

        return self.norm(x + self.out_proj(attended))

sample_tokens = torch.randn(2, 8, 64)
attention_layer = TransformerAttentionBlock()
output = attention_layer(sample_tokens)
print(f"Input shape:  {sample_tokens.shape}")
print(f"Output shape: {output.shape} (Residual dimension preserved)")`,
        explanation: "Implements scaled dot-product multi-head attention with residual addition and LayerNorm in PyTorch.",
        output: "Input shape:  torch.Size([2, 8, 64])\nOutput shape: torch.Size([2, 8, 64]) (Residual dimension preserved)",
      },
    ],
    layers: [
      {
        name: "Input Embedding Space",
        role: "Token & Vector Encoding",
        technology: "Token Embeddings + Positional Encoding",
        details: "Converts discrete categorical input tokens into continuous dense geometric vectors.",
      },
      {
        name: "Hidden Non-Linear Layers",
        role: "Feature Extraction & Activation",
        technology: "Dense / Conv Layers, GELU, ReLU",
        details: "Transforms representations through non-linear geometric spaces to learn latent patterns.",
      },
      {
        name: "Self-Attention Mechanism",
        role: "Contextual Cross-Token Routing",
        technology: "Query, Key, Value Projections",
        details: "Dynamically weighs importance of every other token in the sequence relative to current token.",
      },
      {
        name: "Output Projection & Logits",
        role: "Classification & Probability Distribution",
        technology: "Softmax, Cross-Entropy Loss",
        details: "Produces normalized probability distribution across classification vocabulary.",
      },
    ],
  },

  // 15. Cloud Containers & Kubernetes
  "cloud containers": {
    title: "Containerization & Cloud Pod Architecture",
    domain: "Cloud & DevOps Engineering",
    modelType: "cloud_containers",
    modelLabel: "3D Cloud Cluster & Docker Pod Topology",
    modelDescription: "Interactive 3D cluster representing Ingress load balancing, replicated container pods, and persistent storage volumes.",
    summary: "Containers package code and all dependencies together so applications run quickly, reliably, and consistently across any computing environment.",
    theory: {
      overview: "Unlike heavy virtual machines with full guest OS kernels, containers share the host Linux kernel while using namespaces (PID, NET, MNT) and cgroups for process and resource isolation. Kubernetes orchestrates these containers into Pods, managing scaling, self-healing, and zero-downtime rolling updates.",
      howItWorks: [
        "1. Ingress Controller intercepts external traffic, performs SSL termination, and balances traffic across worker nodes.",
        "2. Service Mesh routes traffic to healthy replicated Container Pods across the cluster.",
        "3. Container runtime (containerd/Docker) runs isolated microservices within designated CPU and memory limits.",
        "4. Persistent Volume Claims mount durable network-attached storage outside ephemeral container lifecycles.",
      ],
      realWorldUseCases: [
        "Deploying microservices with automated autoscaling during unexpected traffic surges.",
        "Zero-downtime canary releases: routing 10% of user traffic to a new version to test stability.",
        "Multi-cloud disaster recovery: running identical container artifacts across AWS, GCP, and on-premise servers.",
      ],
      interviewTips: [
        "Explain the difference between a Container (process-level isolation) and a Virtual Machine (hypervisor hardware virtualization).",
        "Describe what happens during a Kubernetes rolling update when a new container image fails its readiness probe.",
        "Know the standard Linux namespace primitives: PID (processes), NET (networking), and MNT (mount points).",
      ],
    },
    codeSnippets: [
      {
        language: "dockerfile",
        title: "Multi-Stage Dockerfile for High Security & Minimal Size",
        code: `# Build Stage
FROM python:3.13-slim AS builder
WORKDIR /app
RUN pip install --no-cache-dir --upgrade pip
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Production Runtime Stage (Zero build tools included)
FROM python:3.13-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY . /app

# Non-root secure user
RUN useradd -u 1001 appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]`,
        explanation: "Multi-stage builds prevent compiler tools and secrets from leaking into the lightweight production image.",
        output: "Successfully built final secure image: ~110MB.",
      },
    ],
    layers: [
      {
        name: "Ingress & Load Balancer",
        role: "External Traffic Ingress",
        technology: "Nginx Ingress / AWS ALB",
        details: "Directs inbound HTTPS traffic, terminates TLS, and load balances across worker node IPs.",
      },
      {
        name: "Replicated Container Pods",
        role: "Isolated Stateless Compute",
        technology: "Docker Containers, Kubernetes Pods",
        details: "Horizontally scalable processes executing microservice logic with automated self-healing.",
      },
      {
        name: "Persistent Storage Volume",
        role: "Durable State Persistence",
        technology: "AWS EBS, NFS, PersistentVolumeClaims",
        details: "Network-attached block storage surviving container crashes and restarts.",
      },
    ],
  },

  // 16. Streaming ETL Pipelines & Warehousing
  "data pipeline": {
    title: "Data Analytics & Streaming ETL Pipelines",
    domain: "Data Analysis & Engineering",
    modelType: "data_pipeline",
    modelLabel: "3D Data Ingestion & Warehouse Pipeline",
    modelDescription: "Visualizes raw streaming data ingestion, transformation processing, and analytical column-store warehouse querying in 3D.",
    summary: "Modern data platforms ingest raw event streams, clean and enrich records through transformation stages, and store them in column-oriented warehouses for analytical querying.",
    theory: {
      overview: "Data engineering pipelines move data from operational sources (databases, clickstreams, logs) into analytics warehouses (BigQuery, Snowflake). The modern pipeline follows ELT (Extract, Load, Transform), preserving raw data while leveraging distributed cloud compute for scalable analytical modeling.",
      howItWorks: [
        "1. Ingestion Layer captures real-time CDC (Change Data Capture) events and transactional database dumps.",
        "2. Stream/Batch Processing cleans null values, deduplicates records, and enforces schema validation.",
        "3. Analytical Warehouse stores data in column-oriented formats (Parquet) optimized for aggregations.",
        "4. Business Intelligence dashboards execute OLAP queries computing metrics like PRI, cohort pass rates, and trends.",
      ],
      realWorldUseCases: [
        "Real-time fraud detection: evaluating credit card transactions against historical fraud ML models in milliseconds.",
        "Placement analytics dashboards: computing university-wide milestone pass rates across thousands of students.",
        "Recommendation engines: aggregating user view histories into vector embeddings for personalized content.",
      ],
      interviewTips: [
        "Explain Row-oriented storage (OLTP for single-record writes) vs. Column-oriented storage (OLAP for aggregations across millions of rows).",
        "Describe Idempotency in data pipelines: ensuring running a pipeline twice produces the exact same clean state.",
        "Know the difference between Star Schema (facts + denormalized dimensions) and Snowflake Schema.",
      ],
    },
    codeSnippets: [
      {
        language: "python",
        title: "ETL Pipeline Transformation using Pandas & SQL",
        code: `import pandas as pd
import numpy as np

def run_placement_analytics_etl(raw_records: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(raw_records)
    df["diagnostic_score"] = df["diagnostic_score"].fillna(0)
    df["roadmap_progress"] = df["roadmap_progress"].clip(0, 100)
    
    df["pri_score"] = (df["diagnostic_score"] * 0.4) + (df["roadmap_progress"] * 0.6)
    
    conditions = [
        df["pri_score"] >= 70,
        df["pri_score"] >= 40
    ]
    choices = ["Campus Ready", "In Progress"]
    df["readiness_tier"] = np.select(conditions, choices, default="Needs Guidance")
    
    return df.groupby("readiness_tier")["pri_score"].agg(["count", "mean"]).reset_index()`,
        explanation: "Cleans raw event records, computes composite indices, and aggregates insights for administrative dashboards.",
        output: "readiness_tier | count | mean\nCampus Ready   | 42    | 84.5\nIn Progress    | 78    | 56.2",
      },
    ],
    layers: [
      {
        name: "Raw Ingestion Stream",
        role: "Event Capture & Streaming Queue",
        technology: "Kafka, AWS Kinesis, Webhooks",
        details: "Captures transactional mutations, user interactions, and test submissions in real-time.",
      },
      {
        name: "Transformation Engine",
        role: "Data Cleaning, Enrichment & Modeling",
        technology: "Python Pandas, Apache Spark, dbt",
        details: "Deduplicates records, validates schemas, computes analytics metrics, and normalizes timestamps.",
      },
      {
        name: "Columnar Analytics Warehouse",
        role: "High-Performance OLAP Storage",
        technology: "PostgreSQL Columnar, Snowflake, Parquet",
        details: "Stores compressed column blocks enabling instant sum/average/group-by queries over millions of records.",
      },
    ],
  },
};

/**
 * Maps any topic title or curriculum keywords to its distinct, specialized 3D model and concept content.
 */
export function getConceptDetails(topicTitle: string, targetRole?: string): ConceptDetail {
  const normTopic = topicTitle.toLowerCase();
  const normRole = (targetRole || "").toLowerCase();

  // 1. CSS Box Model & Layout
  if (
    normTopic.includes("box model") ||
    normTopic.includes("css") ||
    normTopic.includes("html") ||
    normTopic.includes("flexbox") ||
    normTopic.includes("grid layout") ||
    normTopic.includes("responsive design") ||
    normTopic.includes("tailwind") ||
    normTopic.includes("styling")
  ) {
    return { ...CURATED_CONCEPTS["css box model"], title: topicTitle };
  }

  // 2. Git & Version Control
  if (
    normTopic.includes("git") ||
    normTopic.includes("github") ||
    normTopic.includes("branch") ||
    normTopic.includes("commit") ||
    normTopic.includes("merge") ||
    normTopic.includes("rebase") ||
    normTopic.includes("pull request") ||
    normTopic.includes("version control")
  ) {
    return { ...CURATED_CONCEPTS["git branches"], title: topicTitle };
  }

  // 3. React Virtual DOM & Components
  if (
    normTopic.includes("react") ||
    normTopic.includes("vdom") ||
    normTopic.includes("virtual dom") ||
    normTopic.includes("component") ||
    normTopic.includes("hook") ||
    normTopic.includes("usestate") ||
    normTopic.includes("useeffect") ||
    normTopic.includes("next.js") ||
    normTopic.includes("nextjs") ||
    normTopic.includes("jsx")
  ) {
    return { ...CURATED_CONCEPTS["react vdom"], title: topicTitle };
  }

  // 4. Spring Boot & Enterprise Java
  if (
    normTopic.includes("spring") ||
    normTopic.includes("springboot") ||
    normTopic.includes("dependency injection") ||
    normTopic.includes("ioc") ||
    normTopic.includes("hibernate") ||
    normTopic.includes("jpa") ||
    normTopic.includes("restcontroller") ||
    (normRole.includes("java") && (normTopic.includes("backend") || normTopic.includes("api") || normTopic.includes("microservice") || normTopic.includes("controller") || normTopic.includes("service")))
  ) {
    return { ...CURATED_CONCEPTS["spring boot layers"], title: topicTitle };
  }

  // 5. JVM Memory & Garbage Collection
  if (
    normTopic.includes("jvm") ||
    normTopic.includes("garbage collection") ||
    normTopic.includes(" gc") ||
    normTopic.includes("eden") ||
    normTopic.includes("metaspace") ||
    (normRole.includes("java") && (normTopic.includes("memory") || normTopic.includes("heap") || normTopic.includes("collection") || normTopic.includes("multithread")))
  ) {
    return { ...CURATED_CONCEPTS["jvm memory gc"], title: topicTitle };
  }

  // 6. Python Asyncio & GIL
  if (
    normTopic.includes("asyncio") ||
    normTopic.includes("gil") ||
    normTopic.includes("coroutine") ||
    normTopic.includes("event loop") ||
    normTopic.includes("fastapi") ||
    (normRole.includes("python") && (normTopic.includes("async") || normTopic.includes("generator") || normTopic.includes("decorator") || normTopic.includes("multiprocessing")))
  ) {
    return { ...CURATED_CONCEPTS["python asyncio gil"], title: topicTitle };
  }

  // 7. SQL Joins & Relational Databases
  if (
    normTopic.includes("sql") ||
    normTopic.includes("join") ||
    normTopic.includes("relational") ||
    normTopic.includes("postgres") ||
    normTopic.includes("mysql") ||
    normTopic.includes("sqlite") ||
    normTopic.includes("query") ||
    normTopic.includes("window function") ||
    normTopic.includes("cte") ||
    normTopic.includes("database")
  ) {
    return { ...CURATED_CONCEPTS["sql joins"], title: topicTitle };
  }

  // 8. Binary Trees & Heaps
  if (
    normTopic.includes("tree") ||
    normTopic.includes("bst") ||
    normTopic.includes("binary search tree") ||
    normTopic.includes("heap") ||
    normTopic.includes("trie") ||
    normTopic.includes("avl") ||
    normTopic.includes("priority queue")
  ) {
    return { ...CURATED_CONCEPTS["binary tree"], title: topicTitle };
  }

  // 9. Graphs & Dijkstra's Algorithm
  if (
    normTopic.includes("graph") ||
    normTopic.includes("dijkstra") ||
    normTopic.includes("bfs") ||
    normTopic.includes("dfs") ||
    normTopic.includes("shortest path") ||
    normTopic.includes("topological") ||
    normTopic.includes("network")
  ) {
    return { ...CURATED_CONCEPTS["graph network"], title: topicTitle };
  }

  // 10. Dynamic Programming
  if (
    normTopic.includes("dynamic programming") ||
    normTopic.includes("dp") ||
    normTopic.includes("memoization") ||
    normTopic.includes("tabulation") ||
    normTopic.includes("knapsack") ||
    normTopic.includes("longest common") ||
    normTopic.includes("subsequence")
  ) {
    return { ...CURATED_CONCEPTS["dynamic programming"], title: topicTitle };
  }

  // 11. Data Analytics OLAP Cube & Funnels
  if (
    normTopic.includes("olap") ||
    normTopic.includes("cube") ||
    normTopic.includes("pivot") ||
    normTopic.includes("funnel") ||
    normTopic.includes("cohort") ||
    normTopic.includes("eda") ||
    normTopic.includes("pandas") ||
    normTopic.includes("dashboard") ||
    normRole.includes("analyst")
  ) {
    return { ...CURATED_CONCEPTS["data analytics cube"], title: topicTitle };
  }

  // 12. Neural Networks & Transformer AI
  if (
    normTopic.includes("neural") ||
    normTopic.includes("deep learning") ||
    normTopic.includes("transformer") ||
    normTopic.includes("attention") ||
    normTopic.includes("pytorch") ||
    normTopic.includes("cnn") ||
    normTopic.includes("nlp") ||
    normTopic.includes("machine learning") ||
    normTopic.includes("ml") ||
    normTopic.includes("llm") ||
    normRole.includes("ai") ||
    normRole.includes("machine learning")
  ) {
    return { ...CURATED_CONCEPTS["neural networks ai"], title: topicTitle };
  }

  // 13. Cloud Containers & Docker
  if (
    normTopic.includes("docker") ||
    normTopic.includes("container") ||
    normTopic.includes("kubernetes") ||
    normTopic.includes("k8s") ||
    normTopic.includes("pod") ||
    normTopic.includes("cloud") ||
    normTopic.includes("devops") ||
    normTopic.includes("ci/cd") ||
    normTopic.includes("deployment")
  ) {
    return { ...CURATED_CONCEPTS["cloud containers"], title: topicTitle };
  }

  // 14. Data Pipelines & Streaming ETL
  if (
    normTopic.includes("pipeline") ||
    normTopic.includes("etl") ||
    normTopic.includes("kafka") ||
    normTopic.includes("streaming") ||
    normTopic.includes("warehouse") ||
    normTopic.includes("spark")
  ) {
    return { ...CURATED_CONCEPTS["data pipeline"], title: topicTitle };
  }

  // 15. Stack vs Heap Memory
  if (
    normTopic.includes("stack") ||
    normTopic.includes("heap") ||
    normTopic.includes("pointer") ||
    normTopic.includes("reference") ||
    normTopic.includes("memory")
  ) {
    return { ...CURATED_CONCEPTS["memory management"], title: topicTitle };
  }

  // 16. Web Architecture (Full Stack fallback)
  if (
    normTopic.includes("web") ||
    normTopic.includes("full stack") ||
    normTopic.includes("fullstack") ||
    normTopic.includes("client") ||
    normTopic.includes("server") ||
    normTopic.includes("api") ||
    normTopic.includes("rest") ||
    normTopic.includes("http")
  ) {
    return { ...CURATED_CONCEPTS["web architecture"], title: topicTitle };
  }

  // Role-Aware Dynamic Fallback (Never shows generic model for a known domain)
  let fallbackType: Model3DType = "full_stack_architecture";
  if (normRole.includes("java")) {
    fallbackType = "spring_boot_layers";
  } else if (normRole.includes("python")) {
    fallbackType = "python_asyncio_gil";
  } else if (normRole.includes("data analyst") || normRole.includes("analyst")) {
    fallbackType = "data_analytics_cube";
  } else if (normRole.includes("ai") || normRole.includes("machine learning")) {
    fallbackType = "neural_network_ai";
  } else if (normRole.includes("algorithm") || normRole.includes("dsa")) {
    fallbackType = "binary_tree";
  }

  return {
    title: topicTitle,
    domain: targetRole || "Computer Science & Engineering",
    modelType: fallbackType,
    modelLabel: `3D Concept Model: ${topicTitle}`,
    modelDescription: `Interactive 3D structural model visualizing the architectural components and execution flow of ${topicTitle}.`,
    summary: `Technical curriculum breakdown covering core fundamentals, production best practices, and code implementation of ${topicTitle}.`,
    theory: {
      overview: `${topicTitle} is a critical milestone concept in the ${targetRole || "engineering"} curriculum. Mastering this topic equips students to write scalable, production-grade systems and pass technical campus placement interviews.`,
      howItWorks: [
        `1. Fundamental Principles: Establishes the foundational logic and design patterns required for ${topicTitle}.`,
        `2. Execution & Data Flow: Traces how inputs are processed, validated, and transformed across component boundaries.`,
        `3. Error Handling & Edge Cases: Enforces defensive programming and resilience under boundary conditions.`,
        `4. Optimization & Profiling: Analyzing algorithmic complexity (Time: O(log N) / O(N), Space: O(1) / O(N)).`,
      ],
      realWorldUseCases: [
        `Production implementation of ${topicTitle} within scalable cloud environments.`,
        `Optimizing performance bottlenecks and memory consumption in enterprise software.`,
        `Standard industry design pattern tested during campus recruitment technical evaluations.`,
      ],
      interviewTips: [
        `Clearly articulate the trade-offs between space and time complexity for ${topicTitle}.`,
        `Provide a concrete real-world example of where you would choose this approach over alternatives.`,
        `Be prepared to write clean, syntax-error-free code on a whiteboard or online code editor.`,
      ],
    },
    codeSnippets: [
      {
        language: normRole.includes("java") ? "java" : normRole.includes("python") ? "python" : "typescript",
        title: `Practical Implementation: ${topicTitle}`,
        code: normRole.includes("java")
          ? `// Java Demonstration for ${topicTitle}
public class ConceptRunner {
    public static void main(String[] args) {
        System.out.println("Executing verified enterprise logic for: ${topicTitle}");
    }
}`
          : normRole.includes("python")
          ? `# Python Demonstration for ${topicTitle}
def execute_concept():
    print("Executing verified domain logic for: ${topicTitle}")

if __name__ == "__main__":
    execute_concept()`
          : `// TypeScript Client for ${topicTitle}
export function executeConcept() {
    console.log("Executing verified client logic for: ${topicTitle}");
}`,
        explanation: `Demonstrates clean structure, defensive boundary validation, and standard transformation idioms for ${topicTitle}.`,
        output: `Execution Output: Concept '${topicTitle}' executed successfully.`,
      },
    ],
    layers: [
      {
        name: "Input & Parameter Ingestion",
        role: "Validation & Type Enforcement",
        technology: "Input Guards, Type Constraints",
        details: "Sanitizes inputs and verifies non-null boundary conditions before execution.",
      },
      {
        name: "Core Processing Engine",
        role: "Domain Logic & Algorithmic Transformation",
        technology: "Optimized Logic Kernel",
        details: "Executes the main computational algorithm with minimal overhead.",
      },
      {
        name: "Output Verification & Logging",
        role: "Result Serialization & Telemetry",
        technology: "Structured Payloads",
        details: "Serializes the outcome for consumer services or persistence layers.",
      },
    ],
  };
}
