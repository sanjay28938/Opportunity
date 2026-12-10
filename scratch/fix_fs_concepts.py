with open("backend/scripts/curriculum_tasks_fullstack.py", "r", encoding="utf-8") as f:
    text = f.read()

# Task 186
text = text.replace(
    '"requires_concepts": ["fs_v2_w1d1_dns_http", "fs_v2_w1d1_html5_semantics", "fs_v2_w1d1_browser_rendering"]',
    '"requires_concepts": ["d3_w1d1_c1", "d3_w1d1_c2", "d3_w1d1_c3", "d3_w1d1_c4"]'
)

# Task 187
text = text.replace(
    '"requires_concepts": ["fs_v2_w1d2_box_model", "fs_v2_w1d2_css_selectors_specificity", "fs_v2_w1d2_cascade_inheritance"]',
    '"requires_concepts": ["d3_w1d2_c1", "d3_w1d2_c2", "d3_w1d2_c3", "d3_w1d2_c4"]'
)

# Task 188
text = text.replace(
    '"requires_concepts": ["fs_v2_w1d3_flexbox_layout", "fs_v2_w1d3_grid_systems", "fs_v2_w1d3_responsive_media_queries"]',
    '"requires_concepts": ["d3_w1d3_c1", "d3_w1d3_c2", "d3_w1d3_c3", "d3_w1d3_c4"]'
)

# Task 189
text = text.replace(
    '"requires_concepts": ["fs_v2_w1d4_js_primitives_objects", "fs_v2_w1d4_functions_arrow_scope", "fs_v2_w1d4_hoisting_closures"]',
    '"requires_concepts": ["fs_v2_w1d4_js_engine", "fs_v2_w1d4_types_coercion", "fs_v2_w1d4_functions_scope"]'
)

# Task 190
text = text.replace(
    '"requires_concepts": ["fs_v2_w1d5_dom_tree_querying", "fs_v2_w1d5_dom_manipulation", "fs_v2_w1d5_traversal_attributes"]',
    '"requires_concepts": ["fs_v2_w1d5_dom_tree", "fs_v2_w1d5_element_selection", "fs_v2_w1d5_dynamic_dom_mutation"]'
)

with open("backend/scripts/curriculum_tasks_fullstack.py", "w", encoding="utf-8") as f:
    f.write(text)

print("Updated Full Stack Days 1-5 requires_concepts")
