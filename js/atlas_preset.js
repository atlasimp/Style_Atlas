// 🧭 Atlas Preset - shows only the widgets of the chosen mode, filters the 'variation' dropdown to the variations
// of the chosen look (v5.2), and adds an "Apply to linked nodes" button that copies the preset into the visible
// dropdowns of the Atlas nodes wired to its atlas_preset output.
// The button is a convenience: the preset is always applied in Python when the graph runs.
import { app } from "../../scripts/app.js";
import { BYPASS, RANDOM, W, V, setVisible, fit, sectionLabel, hookNode, strip } from "./atlas_common.js";

const NODE = "AtlasPreset";
const MODE_PRESET = "🧭 Workflow preset", MODE_TEST = "🧪 Test prompt", MODE_SWEEP = "🧪 Test sweep";
const VAR_DEFAULT = "Default";
const PART = { CharacterAtlas: "character", SettingAtlas: "setting", StyleAtlasNode: "style" };
let PRESETS = null, VARS = null, MAP = null, LOADING = null;

async function data() {
    if (PRESETS && VARS && MAP) return;
    LOADING ??= (async () => {
        try {
            const d = await (await fetch("/atlas_preset/data")).json();
            PRESETS = d.presets || {};
            VARS = d.variations || {};
            MAP = await (await fetch("/atlas/thumbmap")).json();
        } catch (e) { console.warn("[Atlas Preset] data not loaded", e); }
    })();
    await LOADING;
}

/** Variation list of the chosen look ([] = look without people / unknown). */
function variationsFor(look) {
    if (!VARS) return null;
    if (!look || look.includes(RANDOM)) return [];
    return VARS[look] || [];
}

function filterVariation(node, show) {
    const w = W(node, "variation");
    if (!w) return;
    w.__atlasAll ??= [...(w.options?.values || [])];
    const list = variationsFor(V(node, "workflow_preset"));
    if (list === null) {                       // data not loaded yet: keep everything, retry later
        data().then(() => { try { refresh(node); } catch (e) { /* ignore */ } });
        setVisible(w, show);
        return;
    }
    const look = V(node, "workflow_preset");
    const randomLook = look.includes(RANDOM);
    const values = list.length ? [VAR_DEFAULT, RANDOM, ...list] : [VAR_DEFAULT, RANDOM];
    if (w.options) w.options.values = values;
    if (!values.includes(strip(w.value))) w.value = VAR_DEFAULT;
    setVisible(w, show && (list.length > 0 || randomLook));
}

function refresh(node) {
    const mode = V(node, "mode");
    const off = mode === BYPASS || mode === "";
    const test = mode === MODE_TEST || mode === MODE_SWEEP;
    const usePreset = mode === MODE_PRESET || (test && W(node, "apply_preset_to_tests")?.value);
    setVisible(W(node, "workflow_preset"), !off && usePreset);
    filterVariation(node, !off && mode === MODE_PRESET);
    setVisible(W(node, "test_prompt"), mode === MODE_TEST);
    for (const n of ["test_category", "difficulty", "apply_preset_to_tests"]) setVisible(W(node, n), test);
    setVisible(W(node, "sweep_index"), mode === MODE_SWEEP);
    const aT = W(node, "section_advanced");
    setVisible(aT, !off);
    const open = !off && sectionLabel(aT, "ADVANCED", 0);
    for (const n of ["prompt_length", "override", "negative"]) setVisible(W(node, n), open);
    setVisible(node.__atlasApply, !off && usePreset);
    fit(node);
}

/** value in the preset -> exact dropdown entry of the target widget (IDs, labels or 🎲 tokens). */
function toEntry(target, widget, value) {
    const vals = (widget.options?.values || []).map(strip);
    const v = String(value).trim();
    if (vals.includes(v)) return v;
    const ids = MAP?.[target.comfyClass]?.[widget.name] || {};
    for (const [label, id] of Object.entries(ids)) if (String(id).toUpperCase() === v.toUpperCase()) return label;
    const hit = vals.find((x) => x.toLowerCase() === v.toLowerCase());
    return hit ?? null;
}

async function applyToLinked(node) {
    await data();
    const label = V(node, "workflow_preset");
    const preset = PRESETS?.[label];
    if (!preset) { alert("Pick a workflow preset first (not 🎲 Random)."); return; }
    const slot = node.outputs?.findIndex((o) => o.name === "atlas_preset");
    const links = slot >= 0 ? node.outputs[slot].links || [] : [];
    let done = 0, missed = [];
    for (const id of links) {
        const link = app.graph.links?.[id] ?? app.graph.links?.get?.(id);
        const target = link && app.graph.getNodeById(link.target_id);
        const part = target && PART[target.comfyClass];
        if (!part) continue;
        for (const [k, v] of Object.entries(preset[part] || {})) {
            if (k === "subjects") {
                const want = String(v).split(",").map((s) => s.trim());
                for (const w of target.widgets || []) if (w.name.startsWith("subject: ")) w.value = want.includes(w.name.slice(9));
                continue;
            }
            const w = W(target, k);
            if (!w) { missed.push(`${k}`); continue; }
            const entry = toEntry(target, w, v);
            if (entry === null) { missed.push(`${k}=${v}`); continue; }
            w.value = entry;
            try { w.callback?.(w.value); } catch (e) { /* ignore */ }
        }
        done++;
    }
    app.graph.setDirtyCanvas(true, true);
    if (!done) alert("Wire the atlas_preset output to a Character, Setting or Style Atlas node first.");
    else if (missed.length) console.warn("[Atlas Preset] not applied:", missed);
}

app.registerExtension({
    name: "AtlasPreset.UI",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== NODE) return;
        data();
        const created = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            const r = created?.apply(this, arguments);
            try {
                this.__atlasApply = this.addWidget("button", "⇢ Apply to linked nodes", null, () => applyToLinked(this));
                this.__atlasApply.serialize = false;
            } catch (e) { console.warn(e); }
            return r;
        };
        hookNode(nodeType, refresh);
    },
});
