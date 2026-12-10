import React from "react";
import { renderToStaticMarkup } from "react-dom/server";

// Ensure React is globally available for components relying on JSX transform
(globalThis as any).React = React;

// Pack A
import ArrayMemoryLayoutVisualizer from "../src/components/curriculum/visualizers/packA/ArrayMemoryLayoutVisualizer";
import ControlFlowVisualizer from "../src/components/curriculum/visualizers/packA/ControlFlowVisualizer";
import FunctionCallLifecycleVisualizer from "../src/components/curriculum/visualizers/packA/FunctionCallLifecycleVisualizer";
import LoopExecutionFlowVisualizer from "../src/components/curriculum/visualizers/packA/LoopExecutionFlowVisualizer";
import StringSlicingVisualizer from "../src/components/curriculum/visualizers/packA/StringSlicingVisualizer";
import VariableReferenceMemoryVisualizer from "../src/components/curriculum/visualizers/packA/VariableReferenceMemoryVisualizer";
import ExecutionCallStackVisualizer from "../src/components/curriculum/visualizers/packA/ExecutionCallStackVisualizer";
import CodeTraceVisualizer from "../src/components/curriculum/visualizers/packA/CodeTraceVisualizer";

// Pack B
import ExceptionFlowVisualizer from "../src/components/curriculum/visualizers/packB/ExceptionFlowVisualizer";
import HashMapBucketsVisualizer from "../src/components/curriculum/visualizers/packB/HashMapBucketsVisualizer";
import JVMMemoryVisualizer from "../src/components/curriculum/visualizers/packB/JVMMemoryVisualizer";
import OOPObjectsVisualizer from "../src/components/curriculum/visualizers/packB/OOPObjectsVisualizer";
import ThreadTimelineVisualizer from "../src/components/curriculum/visualizers/packB/ThreadTimelineVisualizer";

// Pack C
import CSSBoxModelVisualizer from "../src/components/curriculum/visualizers/packC/CSSBoxModelVisualizer";
import DOMTreeVisualizer from "../src/components/curriculum/visualizers/packC/DOMTreeVisualizer";
import DockerContainerEngineVisualizer from "../src/components/curriculum/visualizers/packC/DockerContainerEngineVisualizer";
import EventLoopVisualizer from "../src/components/curriculum/visualizers/packC/EventLoopVisualizer";
import SQLJoinsVisualizer from "../src/components/curriculum/visualizers/packC/SQLJoinsVisualizer";
import HTTPRequestResponseVisualizer from "../src/components/curriculum/visualizers/packC/HTTPRequestResponseVisualizer";
import ReactFiberTreeVisualizer from "../src/components/curriculum/visualizers/packC/ReactFiberTreeVisualizer";
import MiddlewarePipelineVisualizer from "../src/components/curriculum/visualizers/packC/MiddlewarePipelineVisualizer";
import DatabaseBTreeVisualizer from "../src/components/curriculum/visualizers/packC/DatabaseBTreeVisualizer";
import JWTAuthFlowVisualizer from "../src/components/curriculum/visualizers/packC/JWTAuthFlowVisualizer";
import CICDPipelineVisualizer from "../src/components/curriculum/visualizers/packC/CICDPipelineVisualizer";
import FlexboxGridLayoutVisualizer from "../src/components/curriculum/visualizers/packC/FlexboxGridLayoutVisualizer";
import LayeredArchitectureVisualizer from "../src/components/curriculum/visualizers/packC/LayeredArchitectureVisualizer";
import LexicalScopeClosureVisualizer from "../src/components/curriculum/visualizers/packC/LexicalScopeClosureVisualizer";

// Pack D
import ExcelGridVisualizer from "../src/components/curriculum/visualizers/packD/ExcelGridVisualizer";
import TableOperationsVisualizer from "../src/components/curriculum/visualizers/packD/TableOperationsVisualizer";
import SQLStepperVisualizer from "../src/components/curriculum/visualizers/packD/SQLStepperVisualizer";
import StatisticalDistributionsVisualizer from "../src/components/curriculum/visualizers/packD/StatisticalDistributionsVisualizer";

import { CLIENT_VISUALIZER_REGISTRY } from "../src/components/curriculum/visualizers/registry";

interface RepairedVisualizerSpec {
  name: string;
  component: React.ComponentType<any>;
  steps: number[];
  boundarySteps: number[];
}

const REPAIRED_VISUALIZERS: RepairedVisualizerSpec[] = [
  { name: "ArrayMemoryLayoutVisualizer", component: ArrayMemoryLayoutVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "ControlFlowVisualizer", component: ControlFlowVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "FunctionCallLifecycleVisualizer", component: FunctionCallLifecycleVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "LoopExecutionFlowVisualizer", component: LoopExecutionFlowVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "StringSlicingVisualizer", component: StringSlicingVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "ExceptionFlowVisualizer", component: ExceptionFlowVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "HashMapBucketsVisualizer", component: HashMapBucketsVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "JVMMemoryVisualizer", component: JVMMemoryVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "OOPObjectsVisualizer", component: OOPObjectsVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "ThreadTimelineVisualizer", component: ThreadTimelineVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "CSSBoxModelVisualizer", component: CSSBoxModelVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "DOMTreeVisualizer", component: DOMTreeVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "DockerContainerEngineVisualizer", component: DockerContainerEngineVisualizer, steps: [0, 1, 2], boundarySteps: [-1, 999] },
  { name: "EventLoopVisualizer", component: EventLoopVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
  { name: "SQLJoinsVisualizer", component: SQLJoinsVisualizer, steps: [0, 1, 2, 3], boundarySteps: [-1, 999] },
];

const REGRESSION_VISUALIZERS: { name: string; component: React.ComponentType<any> }[] = [
  { name: "VariableReferenceMemoryVisualizer", component: VariableReferenceMemoryVisualizer },
  { name: "ExecutionCallStackVisualizer", component: ExecutionCallStackVisualizer },
  { name: "CodeTraceVisualizer", component: CodeTraceVisualizer },
  { name: "HTTPRequestResponseVisualizer", component: HTTPRequestResponseVisualizer },
  { name: "ReactFiberTreeVisualizer", component: ReactFiberTreeVisualizer },
  { name: "MiddlewarePipelineVisualizer", component: MiddlewarePipelineVisualizer },
  { name: "DatabaseBTreeVisualizer", component: DatabaseBTreeVisualizer },
  { name: "JWTAuthFlowVisualizer", component: JWTAuthFlowVisualizer },
  { name: "CICDPipelineVisualizer", component: CICDPipelineVisualizer },
  { name: "FlexboxGridLayoutVisualizer", component: FlexboxGridLayoutVisualizer },
  { name: "LayeredArchitectureVisualizer", component: LayeredArchitectureVisualizer },
  { name: "LexicalScopeClosureVisualizer", component: LexicalScopeClosureVisualizer },
  { name: "ExcelGridVisualizer", component: ExcelGridVisualizer },
  { name: "TableOperationsVisualizer", component: TableOperationsVisualizer },
  { name: "SQLStepperVisualizer", component: SQLStepperVisualizer },
  { name: "StatisticalDistributionsVisualizer", component: StatisticalDistributionsVisualizer },
];

async function runVisualizerTests() {
  console.log("=================================================");
  console.log("OPPORTUNITYAI PHASE 3C — VISUALIZER TEST HARNESS");
  console.log("=================================================\n");

  let passedTests = 0;
  let totalTests = 0;
  const errors: string[] = [];

  // 1. Verify 15 Repaired Visualizers: DOM/SVG Mutations & Boundary Safety
  console.log("--- SECTION 1: 15 REPAIRED VISUALIZERS (DOM/SVG MUTATION & BOUNDARY TESTS) ---");
  for (const v of REPAIRED_VISUALIZERS) {
    totalTests++;
    try {
      const Comp = v.component;
      const htmlSteps: string[] = [];

      // Render through each test step
      for (const step of v.steps) {
        let changedKey = "";
        let changedVal: any = null;
        const onParamChange = (k: string, val: any) => {
          changedKey = k;
          changedVal = val;
        };

        const html = renderToStaticMarkup(
          React.createElement(Comp, {
            activeStep: step,
            params: {},
            reducedMotion: false,
            onParamChange,
          })
        );
        htmlSteps.push(html);
      }

      // Verify DOM mutation between step 0 and subsequent steps
      let distinctHtmlCount = new Set(htmlSteps).size;
      if (distinctHtmlCount < 2) {
        throw new Error(
          `Expected DOM/SVG output to mutate across steps, but all ${htmlSteps.length} step renders produced identical markup!`
        );
      }

      // Verify Boundary Handling
      for (const bStep of v.boundarySteps) {
        const bHtml = renderToStaticMarkup(
          React.createElement(Comp, {
            activeStep: bStep,
            params: {},
            reducedMotion: false,
          })
        );
        if (!bHtml || bHtml.length === 0) {
          throw new Error(`Boundary step ${bStep} rendered empty markup.`);
        }
      }

      console.log(`  ✓ ${v.name}: ${v.steps.length} steps mutated DOM/SVG (${distinctHtmlCount} distinct states), boundaries [${v.boundarySteps.join(", ")}] safe`);
      passedTests++;
    } catch (err: any) {
      console.error(`  ✗ ${v.name}: FAIL - ${err.message}`);
      errors.push(`${v.name}: ${err.message}`);
    }
  }

  // 2. Verify 16 Regression Visualizers Render Safely
  console.log("\n--- SECTION 2: 16 REGRESSION VISUALIZERS (SAFETY & BOUNDARY TESTS) ---");
  for (const v of REGRESSION_VISUALIZERS) {
    totalTests++;
    try {
      const Comp = v.component;
      for (const step of [0, 1, -1, 999]) {
        const html = renderToStaticMarkup(
          React.createElement(Comp, {
            activeStep: step,
            params: {},
            reducedMotion: false,
          })
        );
        if (!html || html.length === 0) {
          throw new Error(`Rendered empty markup at step ${step}.`);
        }
      }
      console.log(`  ✓ ${v.name}: steps 0, 1 and boundaries safe`);
      passedTests++;
    } catch (err: any) {
      console.error(`  ✗ ${v.name}: FAIL - ${err.message}`);
      errors.push(`${v.name}: ${err.message}`);
    }
  }

  // 3. Verify Client Visualizer Registry Integrity
  console.log("\n--- SECTION 3: CLIENT VISUALIZER REGISTRY INTEGRITY ---");
  totalTests++;
  try {
    const registryKeys = Object.keys(CLIENT_VISUALIZER_REGISTRY);
    if (registryKeys.length < 25) {
      throw new Error(`Expected at least 25 registered visualizers, found ${registryKeys.length}`);
    }
    for (const key of registryKeys) {
      const item = CLIENT_VISUALIZER_REGISTRY[key];
      if (!item.title || !item.component) {
        throw new Error(`Registry entry '${key}' is missing title or component`);
      }
      // Test render of default configuration
      const html = renderToStaticMarkup(
        React.createElement(item.component, {
          activeStep: 0,
          params: item.defaultParams || {},
          reducedMotion: false,
        })
      );
      if (!html || html.length === 0) {
        throw new Error(`Registry entry '${key}' rendered empty markup`);
      }
    }
    console.log(`  ✓ Registry Integrity: All ${registryKeys.length} registry entries have valid components and default renders`);
    passedTests++;
  } catch (err: any) {
    console.error(`  ✗ Registry Integrity: FAIL - ${err.message}`);
    errors.push(`Registry Integrity: ${err.message}`);
  }

  console.log("\n=================================================");
  console.log(`TOTAL RESULTS: ${passedTests}/${totalTests} PASSED`);
  if (errors.length > 0) {
    console.log(`FAILED TESTS (${errors.length}):`);
    errors.forEach((e) => console.log(`  - ${e}`));
    console.log("=================================================");
    process.exit(1);
  } else {
    console.log("ALL VISUALIZERS VERIFIED SUCCESSFULLY (0 FAILURES)");
    console.log("=================================================");
    process.exit(0);
  }
}

runVisualizerTests();
