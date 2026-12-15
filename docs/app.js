(() => {
  const depthCopy = {
    simple: {
      clockNote:
        "Think of counting laps around a 9-hour track. Hours go 1 through 9, and instead of resetting to 0, step 9 completes the circle and step 10 begins lap 2 at hour 1.",
      homNote:
        "Take the hour spoke first or do big addition/multiplication first: either path lands on the exact same spoke K.",
      prefixNote:
        "A short summary of length d can only tell 9^d numbers apart. Once you pass 9^d, numbers start sharing the exact same prefix."
    },
    principles: {
      clockNote:
        "For every positive integer N >= 1, K(N) lies in {1..9} via residue class modulo 9 and A(N) = floor((N - 1)/9) + 1 tracks the lap, forming a clean bijection N = 9(A - 1) + K.",
      homNote:
        "Because K(N) mod 9 = N mod 9 on {1..9}, reducing to K defines a homomorphism for both addition and multiplication modulo 9.",
      prefixNote:
        "Repeating (K, A) d times only inspects residue information modulo 9^d. Shifting by 9^d * j leaves all d prefix symbols identical while incrementing the remaining lap."
    },
    formal: {
      clockNote:
        "Lean 4.32.0 core (KidoticCore.lean): encode_injective and encode_surjective certify the bijection on {1..9} x {1..} using only [propext, Quot.sound], and zero_obs_preserves_address certifies state retention using zero axioms.",
      homNote:
        "kVal_add and kVal_mul prove K(x + y) = K(K(x) + K(y)) and K(x * y) = K(K(x) * K(y)) purely from Nat.add_mod / Nat.mul_mod + uniqueness in {1..9}.",
      prefixNote:
        "t2_kPrefix_collides proves by structural induction on d that kPrefix d (n + 9^d * j) = kPrefix d n for all n >= 1 and all j."
    }
  };

  function kVal(n) {
    const r = n % 9;
    return r === 0 ? 9 : r;
  }

  function aVal(n) {
    return Math.floor((n - 1) / 9) + 1;
  }

  function encodeDigits(n) {
    const digits = [];
    let cur = n;
    while (cur >= 1) {
      digits.push(kVal(cur));
      if (cur <= 9) break;
      cur = aVal(cur);
    }
    return digits;
  }

  function kPrefix(n, d) {
    const out = [];
    let cur = n;
    for (let i = 0; i < d; i += 1) {
      out.push(kVal(cur));
      cur = aVal(cur);
    }
    return out;
  }

  let currentDepth = "simple";
  let observed = true;

  function renderDepthNotes() {
    const cfg = depthCopy[currentDepth];
    document.getElementById("clock-depth-note").textContent = cfg.clockNote;
    document.getElementById("hom-depth-note").textContent = cfg.homNote;
    document.getElementById("prefix-depth-note").textContent = cfg.prefixNote;
  }

  function drawClockSvg(n, k, a, isObserved) {
    const svg = document.getElementById("interactive-clock-svg");
    const cx = 180;
    const cy = 180;
    const rRing = 122;
    let html = "";
    html += `<circle cx="${cx}" cy="${cy}" r="148" fill="none" stroke="#E2E8F0" stroke-width="1.5" stroke-dasharray="5 5" />`;
    html += `<circle cx="${cx}" cy="${cy}" r="${rRing}" fill="none" stroke="#CBD5E1" stroke-width="2" />`;

    for (let spoke = 1; spoke <= 9; spoke += 1) {
      const ang = -Math.PI / 2 + (spoke % 9) * ((2 * Math.PI) / 9);
      const x2 = cx + rRing * Math.cos(ang);
      const y2 = cy + rRing * Math.sin(ang);
      const isHit = spoke === k;
      const lineCol = isHit ? (spoke === 9 ? "#DC2626" : "#1D4ED8") : "#CBD5E1";
      html += `<line x1="${cx}" y1="${cy}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${lineCol}" stroke-width="${isHit ? 4 : 1.5}" />`;

      const nx = cx + (rRing + 24) * Math.cos(ang);
      const ny = cy + (rRing + 24) * Math.sin(ang);
      const badgeFill = isHit ? (spoke === 9 ? "#DC2626" : "#1D4ED8") : "#FFFFFF";
      const badgeText = isHit ? "#FFFFFF" : "#0F172A";
      html += `<circle cx="${nx.toFixed(1)}" cy="${ny.toFixed(1)}" r="16" fill="${badgeFill}" stroke="${isHit ? badgeFill : "#CBD5E1"}" stroke-width="1.5" />`;
      html += `<text x="${nx.toFixed(1)}" y="${(ny + 5).toFixed(1)}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="13" font-weight="700" fill="${badgeText}">${spoke}</text>`;
    }

    const centerCol = isObserved ? "#0F172A" : "#DC2626";
    html += `<circle cx="${cx}" cy="${cy}" r="36" fill="${isObserved ? "#FFFFFF" : "#FEF2F2"}" stroke="${centerCol}" stroke-width="3" />`;
    html += `<text x="${cx}" y="${cy - 3}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="11" font-weight="700" fill="${centerCol}">${isObserved ? "N=" + n : "READ=0"}</text>`;
    html += `<text x="${cx}" y="${cy + 14}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="10" fill="#475569">K=${k}, A=${a}</text>`;
    svg.innerHTML = html;
  }

  function updateClockLab() {
    const raw = parseInt(document.getElementById("clock-n").value, 10);
    const n = Number.isFinite(raw) && raw >= 1 ? Math.min(raw, 9999999) : 1;
    const k = kVal(n);
    const a = aVal(n);
    const digits = encodeDigits(n);
    const readout = observed ? n : 0;

    const box = document.getElementById("clock-readout");
    box.className = observed ? "readout-box" : "readout-box muted-state";
    document.getElementById("res-n").textContent = String(n);
    document.getElementById("res-ka").textContent = `(K = ${k}, A = ${a})`;
    document.getElementById("res-eq").textContent = `9 * (${a} - 1) + ${k} = ${9 * (a - 1) + k}`;
    document.getElementById("res-digits").textContent = `[${digits.join(", ")}]`;
    document.getElementById("res-obs").textContent = observed
      ? `observed = true -> readout() = ${readout}`
      : `observed = false -> readout() = 0 (address (K=${k}, A=${a}) preserved)`;

    drawClockSvg(n, k, a, observed);
  }

  function updateHomLab() {
    const xRaw = parseInt(document.getElementById("hom-x").value, 10);
    const yRaw = parseInt(document.getElementById("hom-y").value, 10);
    const x = Number.isFinite(xRaw) && xRaw >= 1 ? xRaw : 1;
    const y = Number.isFinite(yRaw) && yRaw >= 1 ? yRaw : 1;

    const kx = kVal(x);
    const ky = kVal(y);
    const kSumDirect = kVal(x + y);
    const kSumShadow = kVal(kx + ky);
    const kMulDirect = kVal(x * y);
    const kMulShadow = kVal(kx * ky);

    document.getElementById("hom-readout").innerHTML = [
      `<div>x = ${x} -> K(x) = ${kx} | y = ${y} -> K(y) = ${ky}</div>`,
      `<div><strong>Addition:</strong> K(${x} + ${y}) = K(${x + y}) = <strong>${kSumDirect}</strong> | K(${kx} + ${ky}) = <strong>${kSumShadow}</strong> (${kSumDirect === kSumShadow ? "EXACT MATCH" : "MISMATCH"})</div>`,
      `<div><strong>Multiply:</strong> K(${x} * ${y}) = K(${x * y}) = <strong>${kMulDirect}</strong> | K(${kx} * ${ky}) = <strong>${kMulShadow}</strong> (${kMulDirect === kMulShadow ? "EXACT MATCH" : "MISMATCH"})</div>`
    ].join("");
  }

  function updatePrefixLab() {
    const nRaw = parseInt(document.getElementById("pref-n").value, 10);
    const dRaw = parseInt(document.getElementById("pref-d").value, 10);
    const jRaw = parseInt(document.getElementById("pref-j").value, 10);
    const n = Number.isFinite(nRaw) && nRaw >= 1 ? nRaw : 1;
    const d = [1, 2, 3].includes(dRaw) ? dRaw : 2;
    const j = Number.isFinite(jRaw) && jRaw >= 1 ? jRaw : 1;

    const step = Math.pow(9, d);
    const n2 = n + step * j;
    const p1 = kPrefix(n, d);
    const p2 = kPrefix(n2, d);

    document.getElementById("pref-readout").innerHTML = [
      `<div>Depth d = ${d} (ceiling = 9^${d} = ${step} distinct prefixes)</div>`,
      `<div>N_1 = ${n} -> kPrefix(${d}, ${n}) = <strong>[${p1.join(", ")}]</strong> (lap A = ${aVal(n)})</div>`,
      `<div>N_2 = ${n} + ${step} * ${j} = ${n2} -> kPrefix(${d}, ${n2}) = <strong>[${p2.join(", ")}]</strong> (lap A = ${aVal(n2)})</div>`,
      `<div>Status: <strong>${p1.join(",") === p2.join(",") ? "EXACT PREFIX COLLISION" : "DISTINCT"}</strong> (full coordinates stay separated by lap A)</div>`
    ].join("");
  }

  document.querySelectorAll(".depth-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".depth-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      currentDepth = btn.dataset.depth;
      renderDepthNotes();
    });
  });

  document.getElementById("clock-n").addEventListener("input", updateClockLab);
  document.querySelectorAll(".clock-preset").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("clock-n").value = btn.dataset.val;
      updateClockLab();
    });
  });
  document.getElementById("obs-toggle").addEventListener("click", (e) => {
    observed = !observed;
    e.currentTarget.textContent = observed ? "Observation: Active (click to mute to 0)" : "Observation: Muted to 0 (click to restore)";
    updateClockLab();
  });

  document.getElementById("hom-x").addEventListener("input", updateHomLab);
  document.getElementById("hom-y").addEventListener("input", updateHomLab);

  document.getElementById("pref-n").addEventListener("input", updatePrefixLab);
  document.getElementById("pref-d").addEventListener("change", updatePrefixLab);
  document.getElementById("pref-j").addEventListener("input", updatePrefixLab);

  renderDepthNotes();
  updateClockLab();
  updateHomLab();
  updatePrefixLab();
})();
