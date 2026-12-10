"use client";

import { useState } from "react";

interface Instance {
  id: string;
  name: string;
  className: "Dog" | "Cat";
  age: number;
  heapAddress: string;
  fields: { name: string; value: string; type: string }[];
}

interface OOPObjectsVisualizerProps {
  params?: Record<string, any>;
  activeStep?: number;
  reducedMotion?: boolean;
  onParamChange?: (k: string, v: any) => void;
}

export default function OOPObjectsVisualizer({
  params = {},
  activeStep = 0,
  reducedMotion = false,
  onParamChange,
}: OOPObjectsVisualizerProps) {
  const [selectedClass, setSelectedClass] = useState<"Dog" | "Cat">("Dog");
  const [instances, setInstances] = useState<Instance[]>([
    {
      id: "inst-1",
      name: "buddy",
      className: "Dog",
      age: 3,
      heapAddress: "0x4A10",
      fields: [
        { name: "name", value: '"Buddy"', type: "String" },
        { name: "age", value: "3", type: "int" },
        { name: "breed", value: '"Retriever"', type: "String" },
      ],
    },
    {
      id: "inst-2",
      name: "luna",
      className: "Cat",
      age: 2,
      heapAddress: "0x4B80",
      fields: [
        { name: "name", value: '"Luna"', type: "String" },
        { name: "age", value: "2", type: "int" },
        { name: "indoor", value: "true", type: "boolean" },
      ],
    },
  ]);

  // Single Source of Truth: derive active demonstration from activeStep prop
  const effectiveStep = Math.min(Math.max(activeStep ?? 0, 0), 3);

  const stepConfigs = [
    {
      call: null,
      log: "Step 1: Class blueprints defined with virtual method tables (VTables).",
    },
    {
      call: null,
      log: "Step 2: Heap memory allocates instance data with class pointer to Dog vtable.",
    },
    {
      call: {
        instanceId: "inst-1",
        method: "speak",
        output: '"Buddy": "Woof! Woof!" (dispatched via Dog.vtable)',
        vtableTarget: "Dog.speak() overrides Animal.speak()",
      },
      log: "Step 3: Dynamic dispatch routes buddy.speak() -> Dog::speak().",
    },
    {
      call: {
        instanceId: "inst-2",
        method: "speak",
        output: '"Luna": "Meow~" (dispatched via Cat.vtable)',
        vtableTarget: "Cat.speak() overrides Animal.speak()",
      },
      log: "Step 4: Polymorphic substitution: luna.speak() dynamically dispatches to Cat::speak().",
    },
  ];

  const cfg = stepConfigs[effectiveStep];
  const activeCall = cfg.call;
  const logMessage = cfg.log;

  const handleInstantiate = () => {
    onParamChange?.("activeStep", 1);
  };

  const handleCallMethod = (inst: Instance, method: string) => {
    onParamChange?.("activeStep", inst.className === "Dog" ? 2 : 3);
  };

  const handleReset = () => {
    onParamChange?.("activeStep", 0);
  };

  return (
    <div className="space-y-4 text-slate-800">
      {/* Top action bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200">
        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-600 font-semibold uppercase tracking-wider">Class Blueprint:</span>
          <select
            value={selectedClass}
            onChange={(e) => setSelectedClass(e.target.value as "Dog" | "Cat")}
            className="bg-slate-50 text-cyan-700 text-xs px-2.5 py-1.5 rounded-lg border border-slate-300 font-mono focus:outline-none focus:ring-1 focus:ring-cyan-500"
          >
            <option value="Dog">Dog extends Animal</option>
            <option value="Cat">Cat extends Animal</option>
          </select>
          <button
            onClick={handleInstantiate}
            className="px-3 py-1.5 bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold rounded-lg shadow transition flex items-center gap-1.5"
          >
            <span>+</span> new {selectedClass}()
          </button>
        </div>

        <button
          onClick={handleReset}
          className="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 text-xs rounded-lg border border-slate-300 transition"
        >
          Reset Objects
        </button>
      </div>

      {/* Main visualization grid: Class Hierarchy vs Heap Instantiations */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-4">
        {/* Left Column: Class Blueprint & Method VTable (4 cols) */}
        <div className="md:col-span-5 space-y-3">
          <div className="bg-white border border-slate-200 rounded-xl p-3.5 space-y-3">
            <div className="flex items-center justify-between border-b border-slate-200 pb-2">
              <span className="text-xs font-bold text-amber-700 uppercase tracking-wider">
                Metaspace / Class Blueprints
              </span>
              <span className="text-[10px] text-slate-500 font-mono">Bytecode & VTables</span>
            </div>

            {/* Base Class: Animal */}
            <div className="p-2.5 rounded-lg border border-amber-600/40 bg-amber-50 text-xs space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-bold text-amber-700 font-mono">abstract class Animal</span>
                <span className="text-[10px] text-slate-600">extends Object</span>
              </div>
              <div className="font-mono text-[11px] text-slate-600 pl-2">
                <div>- String name</div>
                <div>- int age</div>
                <div className="text-amber-700/80">+ abstract speak()</div>
                <div className="text-emerald-700/80">+ describe()</div>
              </div>
            </div>

            {/* Inheritance arrows */}
            <div className="flex justify-around text-slate-500 text-xs py-0.5">
              <span>▲ extends</span>
              <span>▲ extends</span>
            </div>

            {/* Subclasses Dog and Cat */}
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div
                className={`p-2 rounded-lg border font-mono text-[11px] transition ${
                  selectedClass === "Dog"
                    ? "border-cyan-500 bg-cyan-50 text-cyan-800 ring-1 ring-cyan-500/50"
                    : "border-slate-200 bg-slate-50 text-slate-600"
                }`}
              >
                <div className="font-bold text-slate-900 mb-1">class Dog</div>
                <div className="text-[10px] text-slate-600">- String breed</div>
                <div className="text-[10px] text-cyan-700 font-semibold mt-1">
                  @Override speak() &#123; &quot;Woof!&quot; &#125;
                </div>
              </div>

              <div
                className={`p-2 rounded-lg border font-mono text-[11px] transition ${
                  selectedClass === "Cat"
                    ? "border-purple-500 bg-purple-50 text-purple-800 ring-1 ring-purple-500/50"
                    : "border-slate-200 bg-slate-50 text-slate-600"
                }`}
              >
                <div className="font-bold text-slate-900 mb-1">class Cat</div>
                <div className="text-[10px] text-slate-600">- boolean indoor</div>
                <div className="text-[10px] text-purple-700 font-semibold mt-1">
                  @Override speak() &#123; &quot;Meow~&quot; &#125;
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Heap Memory Objects & Polymorphic Calls (7 cols) */}
        <div className="md:col-span-7 space-y-3">
          <div className="bg-white border border-slate-200 rounded-xl p-3.5 space-y-3">
            <div className="flex items-center justify-between border-b border-slate-200 pb-2">
              <span className="text-xs font-bold text-emerald-700 uppercase tracking-wider">
                Heap Memory: Instantiated Objects ({instances.length})
              </span>
              <span className="text-[10px] text-slate-500 font-mono">Header + vptr + Fields</span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {instances.map((inst) => {
                const isSelected = activeCall?.instanceId === inst.id;
                const isDog = inst.className === "Dog";

                return (
                  <div
                    key={inst.id}
                    className={`rounded-xl p-3 border transition ${
                      isSelected
                        ? "border-emerald-500 bg-emerald-50 shadow-lg shadow-xs"
                        : "border-slate-200 bg-slate-50 hover:border-slate-300"
                    }`}
                  >
                    {/* Object Header */}
                    <div className="flex items-center justify-between mb-2 pb-1.5 border-b border-slate-200">
                      <div>
                        <span className="font-mono text-xs font-bold text-slate-900">{inst.name}</span>
                        <span
                          className={`ml-1.5 text-[10px] px-1.5 py-0.2 rounded font-mono ${
                            isDog ? "bg-cyan-50 text-cyan-700 border border-cyan-200" : "bg-purple-50 text-purple-700 border border-purple-200"
                          }`}
                        >
                          {inst.className}
                        </span>
                      </div>
                      <span className="font-mono text-[10px] text-amber-700">{inst.heapAddress}</span>
                    </div>

                    {/* Object Memory Slots */}
                    <div className="space-y-1 font-mono text-[11px] bg-white p-2 rounded border border-slate-200">
                      <div className="flex justify-between text-[10px] text-slate-500">
                        <span>[vptr -&gt; {inst.className}.vtable]</span>
                        <span>8B</span>
                      </div>
                      {inst.fields.map((f, fIdx) => (
                        <div key={fIdx} className="flex justify-between text-slate-700">
                          <span className="text-slate-600">{f.name}:</span>
                          <span className="text-cyan-700">{f.value}</span>
                        </div>
                      ))}
                    </div>

                    {/* Method Dispatch Buttons */}
                    <div className="flex items-center gap-1.5 mt-2.5 pt-2 border-t border-slate-200">
                      <button
                        onClick={() => handleCallMethod(inst, "speak")}
                        className="flex-1 py-1 px-2 bg-slate-100 hover:bg-slate-200 text-xs font-mono text-cyan-700 rounded border border-slate-300 transition"
                      >
                        .speak()
                      </button>
                      <button
                        onClick={() => handleCallMethod(inst, "describe")}
                        className="flex-1 py-1 px-2 bg-slate-100 hover:bg-slate-200 text-xs font-mono text-emerald-700 rounded border border-slate-300 transition"
                      >
                        .describe()
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>

      {/* Dynamic Polymorphism Call Banner */}
      {activeCall && (
        <div className="p-3 bg-emerald-50 border border-emerald-600/60 rounded-xl text-xs space-y-1 animate-in fade-in duration-200">
          <div className="flex items-center gap-2 font-semibold text-emerald-700">
            <span>⚡ Polymorphic Dynamic Dispatch:</span>
            <span className="font-mono text-slate-900">{activeCall.vtableTarget}</span>
          </div>
          <div className="text-slate-700 font-mono bg-slate-50 p-2 rounded border border-slate-200">
            &gt; {activeCall.output}
          </div>
        </div>
      )}

      {/* Footer console log */}
      <div className="p-2.5 bg-slate-50 border border-slate-200 rounded-lg text-xs font-mono text-slate-600 flex items-center gap-2">
        <span className="text-cyan-700">ℹ</span>
        <span>{logMessage}</span>
      </div>
    </div>
  );
}
