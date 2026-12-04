(() => {
  'use strict';

  const $ = (selector, root = document) => root.querySelector(selector);
  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  };
  const state = { offset: 0, limit: 8, total: 0, selected: null, items: [], overview: null, folded: new Set(), domains: [], domainsReady: null, listRequest: 0 };
  const conjectureState = { offset: 0, limit: 6, total: 0, counts: {}, request: 0, details: new Map() };
  const format = value => Number(value || 0).toLocaleString();
  const api = async path => {
    const response = await fetch(path, { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Request failed (${response.status})`);
    return response.json();
  };

  function setError(container, message, retry) {
    container.replaceChildren();
    const box = el('div', 'state-message');
    box.append(el('strong', '', 'The registry could not be reached'), el('p', '', message));
    const button = el('button', 'retry-button', 'TRY AGAIN');
    button.type = 'button'; button.addEventListener('click', retry);
    box.append(button); container.append(box);
  }

  function renderOverview(data) {
    state.overview = data;
    const registry = data.registry || {};
    const proofs = data.proofs || {};
    $('#stat-total').textContent = format(registry.total);
    $('#stat-named').textContent = format(registry.named);
    $('#stat-verified').textContent = format(proofs.verified_tokens);
    $('#stat-depth').textContent = format(registry.max_depth);
    const verified = Number(proofs.verified_records || 0);
    const unproven = Number(proofs.unproven_records || 0);
    const total = verified + unproven;
    $('#proof-ratio').textContent = total ? `${format(verified)} / ${format(total)}` : '—';
    $('#proof-meter-fill').style.width = total ? `${Math.max(0, Math.min(100, 100 * verified / total))}%` : '0%';
    $('#proof-caption').textContent = total ? `${format(verified)} verified · ${format(unproven)} unproven or failed records` : 'No proof records have been indexed yet.';
    $('#last-updated').textContent = 'REGISTRY ONLINE';
    renderDepth(registry.by_depth || []);
  }

  function renderDepth(entries) {
    const host = $('#depth-chart'); host.replaceChildren();
    if (!entries.length) { host.append(el('div', 'loading-line', 'No depth data available.')); return; }
    const max = Math.max(1, ...entries.map(d => Number(d.count || 0)));
    for (const item of entries) {
      const col = el('div', 'depth-col');
      const count = Number(item.count || 0), named = Number(item.named || 0);
      col.append(el('span', 'depth-value', format(count)));
      const stack = el('div', 'bar-stack');
      const allBar = el('span', 'bar-all'); allBar.style.height = `${Math.max(2, 83 * count / max)}px`;
      const namedBar = el('span', 'bar-named'); namedBar.style.height = `${count ? 83 * Math.min(named, count) / max : 0}px`;
      stack.append(allBar, namedBar); col.append(stack, el('span', 'depth-label', item.depth));
      col.setAttribute('aria-label', `Depth ${item.depth}: ${format(count)} numerical classes, ${format(named)} named`);
      host.append(col);
    }
  }

  function proofBadge(item) {
    const verified = item.proof_status === 'verified';
    return el('span', `evidence-tag ${verified ? 'verified' : 'numerical'}`, verified ? 'LEAN VERIFIED' : 'NUMERICAL MATCH');
  }

  function renderRecords(result) {
    state.items = result.items || []; state.total = Number(result.total || 0);
    const list = $('#records-list'); list.replaceChildren();
    $('#result-count').textContent = `${format(state.total)} STRUCTURES`;
    const pages = Math.max(1, Math.ceil(state.total / state.limit));
    $('#page-label').textContent = `${state.total ? Math.floor(state.offset / state.limit) + 1 : 0} / ${state.total ? pages : 0}`;
    $('#prev-page').disabled = state.offset <= 0;
    $('#next-page').disabled = state.offset + state.limit >= state.total;
    if (!state.items.length) {
      const empty = el('div', 'state-message');
      empty.append(el('strong', '', 'No matching structures'), el('p', '', 'Try another name, depth, or evidence filter.'));
      list.append(empty); return;
    }
    state.items.forEach(item => {
      const card = el('button', `record-card${state.selected === String(item.token_id) ? ' selected' : ''}`);
      card.type = 'button'; card.setAttribute('aria-pressed', String(state.selected === String(item.token_id)));
      const title = item.name || 'Unnamed numerical class';
      const main = el('span', 'record-main'); main.append(el('span', 'record-title', title), el('span', 'record-token', `TOKEN ${String(item.token_id)}`));
      card.append(main, el('span', 'record-depth', `d${item.depth ?? '—'}`), proofBadge(item));
      card.addEventListener('click', () => loadDetail(item));
      list.append(card);
    });
  }

  function escapeXml(value) {
    return String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' })[c]);
  }

  function treeMetrics(tree, depth = 0) {
    if (!tree || tree.kind === 'leaf') return { width: 1, depth: depth + 1 };
    const left = treeMetrics(tree.left, depth + 1), right = treeMetrics(tree.right, depth + 1);
    return { width: left.width + right.width, depth: Math.max(left.depth, right.depth) };
  }

  function makeTreeSvg(tree) {
    if (!tree) return null;
    const metrics = treeMetrics(tree); const width = Math.max(240, metrics.width * 68 + 24);
    const height = Math.max(70, metrics.depth * 52 + 10); const nodes = []; const edges = [];
    let leafIndex = 0;
    function layout(n, depth, path) {
      if (!n || n.kind === 'leaf') {
        const x = 34 + leafIndex++ * 68, y = 25 + depth * 49;
        nodes.push({ x, y, text: n?.symbol ?? '?', leaf: true, path }); return { x, y };
      }
      if (state.folded.has(path)) {
        const x = 34 + leafIndex++ * 68, y = 25 + depth * 49;
        nodes.push({ x, y, text: '…', leaf: false, path }); return { x, y };
      }
      const a = layout(n.left, depth + 1, `${path}L`), b = layout(n.right, depth + 1, `${path}R`);
      const point = { x: (a.x + b.x) / 2, y: 25 + depth * 49 };
      edges.push({ a: point, b: a }, { a: point, b });
      nodes.push({ ...point, text: 'E', leaf: false, path }); return point;
    }
    layout(tree, 0, '');
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', 'Binary expression tree. Press a node to fold or unfold its children.');
    for (const edge of edges) {
      const line = document.createElementNS(svg.namespaceURI, 'line'); line.setAttribute('x1', edge.a.x); line.setAttribute('y1', edge.a.y + 11); line.setAttribute('x2', edge.b.x); line.setAttribute('y2', edge.b.y - 11); line.setAttribute('class', 'tree-edge'); svg.append(line);
    }
    for (const node of nodes) {
      const g = document.createElementNS(svg.namespaceURI, 'g'); g.setAttribute('class', `tree-fold${node.leaf ? '' : ' foldable'}`); g.setAttribute('tabindex', node.leaf ? '-1' : '0');
      if (!node.leaf) { g.setAttribute('role', 'button'); g.setAttribute('aria-label', `${state.folded.has(node.path) ? 'Expand' : 'Fold'} subtree`); }
      const rect = document.createElementNS(svg.namespaceURI, 'rect'); rect.setAttribute('x', node.x - 20); rect.setAttribute('y', node.y - 12); rect.setAttribute('width', '40'); rect.setAttribute('height', '24'); rect.setAttribute('rx', '5'); rect.setAttribute('class', node.leaf ? 'tree-node tree-leaf' : 'tree-node');
      const text = document.createElementNS(svg.namespaceURI, 'text'); text.setAttribute('x', node.x); text.setAttribute('y', node.y); text.setAttribute('class', 'tree-text'); text.textContent = String(node.text);
      g.append(rect, text);
      if (!node.leaf) {
        const toggle = () => { if (state.folded.has(node.path)) state.folded.delete(node.path); else state.folded.add(node.path); renderDetail(state.currentDetail); };
        g.addEventListener('click', toggle); g.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); toggle(); } });
      }
      svg.append(g);
    }
    return svg;
  }

  function addDetailKV(host, label, value) {
    const kv = el('div', 'detail-kv'); kv.append(el('span', '', label), el('b', '', value ?? '—')); host.append(kv);
  }

  function domainLabel(domain) {
    if (domain && typeof domain === 'object') return domain.label || domain.id || domain.domain || 'Domain';
    const match = state.domains.find(d => String(d.id) === String(domain) || String(d.label) === String(domain));
    return match?.label || match?.id || String(domain ?? 'Domain');
  }

  function domainAssumption(domain) {
    const id = domain && typeof domain === 'object' ? (domain.id ?? domain.domain) : domain;
    const match = state.domains.find(d => String(d.id) === String(id) || String(d.label) === String(domain));
    return domain?.assumption || match?.assumption || null;
  }

  function obligationText(obligation) {
    if (typeof obligation === 'string') return obligation;
    if (!obligation || typeof obligation !== 'object') return String(obligation);
    const condition = obligation.condition || obligation.goal || obligation.obligation || obligation.name || 'Obligation';
    const status = obligation.status ? ` [${obligation.status}]` : '';
    const reason = obligation.reason ? ` — ${obligation.reason}` : '';
    return `${condition}${status}${reason}`;
  }

  function appendObligations(host, proof, compact = false) {
    if (proof.obligations == null || (Array.isArray(proof.obligations) && proof.obligations.length === 0)) return;
    host.append(el('p', 'detail-label', 'PLANNER OBLIGATIONS'));
    host.append(el('p', compact ? 'library-text obligation-note' : 'obligation-note', 'Planner hints guide the proof search; a successful full Lean check establishes the certificate.'));
    const list = el('ul', compact ? 'obligation-list compact' : 'obligation-list');
    const obligations = Array.isArray(proof.obligations) ? proof.obligations : [proof.obligations];
    obligations.forEach(obligation => list.append(el('li', '', obligationText(obligation))));
    host.append(list);
  }

  function appendLeanSource(host, source, compact = false) {
    if (!source) return;
    const details = el('details', `source-details${compact ? ' compact' : ''}`);
    const summary = el('summary', '', 'View Lean source');
    const code = el('pre', 'lean-source'); code.append(el('code', '', source));
    details.append(summary, code); host.append(details);
  }

  function renderDetail(item) {
    if (!item) return;
    state.currentDetail = item;
    const panel = $('#detail-panel'); panel.replaceChildren();
    const content = el('div', 'detail-content');
    const top = el('div', 'detail-top'); const titleBlock = el('div');
    titleBlock.append(el('p', 'eyebrow', 'NUMERICAL SIGNATURE CLASS'), el('h3', 'detail-name', item.name || 'Unnamed class'), el('div', 'detail-id', `TOKEN ${String(item.token_id)}`));
    const copy = el('button', 'copy-button', 'COPY EXPRESSION'); copy.type = 'button';
    copy.addEventListener('click', async () => { try { await navigator.clipboard.writeText(item.canonical || ''); showToast('Canonical expression copied'); } catch { showToast('Clipboard is unavailable in this context'); } });
    top.append(titleBlock, copy); content.append(top);
    const badgeWrap = el('div', 'detail-status');
    const statusBadge = proofBadge(item);
    if (item.proof_status === 'verified') statusBadge.textContent = 'LEAN RECORD · DOMAIN-SPECIFIC';
    badgeWrap.append(statusBadge); content.append(badgeWrap);
    content.append(el('p', 'detail-label', 'CANONICAL EXPRESSION'));
    content.append(el('div', 'expression-box', item.canonical || 'Canonical expression unavailable.'));
    content.append(el('p', 'detail-label', 'BINARY EXPRESSION TREE · SELECT E TO FOLD'));
    const treeBox = el('div', 'tree-box'); const svg = makeTreeSvg(item.tree); if (svg) treeBox.append(svg); else treeBox.append(el('span', 'loading-line', 'Tree unavailable.'));
    content.append(treeBox);
    const grid = el('div', 'detail-grid'); addDetailKV(grid, 'DEPTH', item.depth); addDetailKV(grid, 'NODE COUNT', item.node_count); addDetailKV(grid, 'CLASS SIZE', item.class_size); addDetailKV(grid, 'SOURCE EXPERIMENT', item.source_experiment); content.append(grid);
    content.append(el('p', 'detail-label', 'PROOF DOMAINS'));
    const domains = el('div', 'domain-list');
    (item.proof_domains || []).forEach(domain => domains.append(el('span', 'domain-chip', domain)));
    if (!domains.childNodes.length) domains.append(el('span', 'no-proof', 'No domain-specific Lean record is attached. This is currently a numerical match.'));
    content.append(domains);
    const selectedDomains = item.proof_domains || [];
    const domainAssumptions = selectedDomains.map(domain => domainAssumption(domain)).filter(Boolean);
    const assumptions = item.assumptions || item.proof_assumptions || domainAssumptions;
    if (assumptions.length) {
      content.append(el('p', 'detail-label', 'EXPLICIT ASSUMPTIONS'));
      assumptions.forEach(a => content.append(el('p', 'assumption', typeof a === 'string' ? a : (a.text || a.statement || JSON.stringify(a)))));
    }
    content.append(el('p', 'detail-label', 'PROOF RECORDS & OBLIGATIONS'));
    const records = item.proofs || [];
    if (!records.length) content.append(el('p', 'no-proof', item.proof_status === 'verified' ? 'Verified status is recorded, but proof detail was not returned for this token.' : 'No proof record is attached. Numerical agreement is not a formal proof.'));
    records.forEach(proof => content.append(proofRecordNode(proof)));
    $('#detail-panel').append(content);
  }

  function proofRecordNode(proof) {
    const record = el('div', 'proof-record'); const head = el('div', 'proof-record-head');
    head.append(el('b', '', proof.target || 'Proof record'), el('span', `evidence-tag ${proof.status === 'verified' ? 'verified' : 'numerical'}`, proof.status === 'verified' ? 'LEAN VERIFIED' : String(proof.status || 'UNPROVEN').toUpperCase())); record.append(head);
    if (proof.domain) {
      record.append(el('p', '', `Domain: ${domainLabel(proof.domain)}`));
      const assumption = domainAssumption(proof.domain);
      if (assumption) record.append(el('p', 'assumption', `Assumption: ${assumption}`));
    }
    appendLeanSource(record, proof.source, true);
    appendObligations(record, proof, true);
    if (proof.diagnostics) record.append(el('p', proof.status === 'verified' ? '' : 'failed', `Diagnostics: ${Array.isArray(proof.diagnostics) ? proof.diagnostics.join('; ') : proof.diagnostics}`));
    if (proof.axioms?.length) record.append(el('p', '', `Axioms: ${proof.axioms.join(', ')}`));
    return record;
  }

  async function loadDetail(item) {
    state.selected = String(item.token_id); state.folded.clear(); renderRecords({ items: state.items, total: state.total });
    const panel = $('#detail-panel'); panel.replaceChildren(el('div', 'loading-card', 'Loading expression and evidence…'));
    try {
      const detail = await api(`/api/tokens/${encodeURIComponent(String(item.token_id))}`);
      if (state.domainsReady) await state.domainsReady;
      if (state.selected !== String(item.token_id)) return;
      renderDetail({ ...item, ...detail, token_id: String(detail.token_id ?? item.token_id) });
    } catch (error) { setError(panel, error.message, () => loadDetail(item)); }
  }

  function queryString() {
    const params = new URLSearchParams(); const q = $('#search-input').value.trim();
    params.set('q', q); params.set('named', $('#named-filter').value); params.set('proof', $('#proof-filter').value); params.set('sort', $('#sort-filter').value); params.set('offset', state.offset); params.set('limit', state.limit);
    return params.toString();
  }

  async function loadRecords() {
    const list = $('#records-list'); const request = ++state.listRequest;
    list.setAttribute('aria-busy', 'true');
    try {
      const result = await api(`/api/tokens?${queryString()}`);
      if (request === state.listRequest) renderRecords(result);
    } catch (error) {
      if (request === state.listRequest) setError(list, error.message, loadRecords);
    } finally {
      if (request === state.listRequest) list.removeAttribute('aria-busy');
    }
  }

  async function loadOverview() {
    const chart = $('#depth-chart');
    try { renderOverview(await api('/api/overview')); }
    catch (error) {
      $('#last-updated').textContent = 'OFFLINE';
      setError(chart, error.message, loadOverview);
    }
  }

  function renderProofLibrary(data) {
    const items = data.items || []; const host = $('#proof-library-list'); host.replaceChildren();
    $('#proof-library-count').textContent = `${format(items.length)} PROOF RECORDS`;
    if (!items.length) { host.append(el('div', 'state-message', 'No proof records have been indexed yet.')); return; }
    for (const proof of items) {
      const card = el('details', 'library-card');
      const summary = el('summary', 'library-summary');
      const main = el('span', 'library-main');
      const meta = [proof.domain ? domainLabel(proof.domain) : 'Domain not specified'];
      if (proof.depth != null) meta.push(`depth ${proof.depth}`);
      if (proof.node_count != null) meta.push(`${format(proof.node_count)} nodes`);
      main.append(el('b', '', proof.target || 'Unnamed proof target'), el('small', '', meta.join(' · ')));
      summary.append(main, el('span', `evidence-tag ${proof.status === 'verified' ? 'verified' : 'numerical'}`, proof.status === 'verified' ? 'LEAN VERIFIED' : String(proof.status || 'UNPROVEN').toUpperCase()), el('span', 'library-chevron', '+'));
      card.append(summary);
      const body = el('div', 'library-body');
      const expression = el('div', 'expression-box', proof.canonical || (proof.tree_hex ? `tree ${proof.tree_hex}` : 'Construction or target details are not included in this record.'));
      body.append(el('p', 'detail-label', 'TARGET'), expression);
      const metrics = el('div', 'library-metrics');
      if (proof.depth != null) metrics.append(el('span', '', `DEPTH ${proof.depth}`));
      if (proof.node_count != null) metrics.append(el('span', '', `${format(proof.node_count)} NODES`));
      if (metrics.childNodes.length) body.append(metrics);
      if (proof.domain) {
        body.append(el('p', 'detail-label', 'DOMAIN & ASSUMPTION'));
        body.append(el('p', 'library-text', `${domainLabel(proof.domain)}${domainAssumption(proof.domain) ? ` — ${domainAssumption(proof.domain)}` : ''}`));
      }
      appendLeanSource(body, proof.source);
      appendObligations(body, proof);
      if (proof.diagnostics) { body.append(el('p', 'detail-label', 'DIAGNOSTICS')); body.append(el('p', `library-text ${proof.status === 'verified' ? '' : 'failed'}`, Array.isArray(proof.diagnostics) ? proof.diagnostics.join('; ') : proof.diagnostics)); }
      const foot = el('div', 'library-foot'); foot.append(el('span', '', proof.token_id != null ? `TOKEN ${String(proof.token_id)}` : 'INDEPENDENT CONSTRUCTION RECORD'));
      if (proof.token_id != null) { const open = el('button', 'copy-button', 'OPEN REGISTRY ENTRY →'); open.type = 'button'; open.addEventListener('click', () => { $('#named-filter').value = 'all'; $('#proof-filter').value = 'all'; $('#search-input').value = String(proof.token_id); state.offset = 0; loadRecords().then(() => { const match = state.items.find(row => String(row.token_id) === String(proof.token_id)); if (match) { loadDetail(match); $('#discoveries').scrollIntoView({ behavior: 'smooth' }); } }); }); foot.append(open); }
      body.append(foot); card.append(body); host.append(card);
    }
  }

  async function loadProofLibrary() {
    const host = $('#proof-library-list');
    try {
      const data = await api('/api/proofs');
      if (state.domainsReady) await state.domainsReady;
      renderProofLibrary(data);
    }
    catch (error) { setError(host, error.message, loadProofLibrary); }
  }

  async function loadDomains() {
    try {
      const data = await api('/api/domains');
      state.domains = Array.isArray(data) ? data : (data.items || data.domains || []);
    } catch { state.domains = []; }
  }

  function compactNumber(value, fallback = '—') {
    if (value === undefined || value === null || value === '') return fallback;
    if (typeof value === 'number' && !Number.isFinite(value)) return fallback;
    const number = Number(value);
    return Number.isFinite(number) ? number.toPrecision(9).replace(/(?:\.0+|(?:(\.\d*?)0+))(?=e|$)/, '$1') : (typeof value === 'string' ? value : fallback);
  }
  function renderPiRecord(item) {
    const card = el('article', 'pi-record');
    const lead = el('div', 'pi-record-lead');
    lead.append(el('span', 'conjecture-id', displayValue(item.id, 'Branch-angle record')),
      el('span', 'pi-scope', displayValue(item.scope, 'imaginary_component').replaceAll('_', ' ').toUpperCase()));
    const content = el('div', 'pi-record-content');
    const expressions = el('div', 'pi-expressions');
    expressions.append(el('div', 'pi-expression', `EXPRESSION\n${displayValue(item.expression, 'Expression unavailable.')}`),
      el('span', 'pi-expression-sign', '·'),
      el('div', 'pi-expression', `NEGATIVE EXPRESSION\n${displayValue(item.negative_expression, 'Negative-argument expression unavailable.')}`));
    const numeric = item.numeric_value && typeof item.numeric_value === 'object' ? item.numeric_value : {};
    const piEstimate = numeric.imag == null ? '—' : compactNumber(-Number(numeric.imag), '—');
    const estimate = el('div', 'pi-estimate');
    estimate.append(el('span', 'pi-estimate-label', 'BRANCH ANGLE ESTIMATE'), el('strong', '', `−Im(expression) ≈ ${piEstimate}`), el('span', 'pi-euler', 'θ = −Im(expression) · e^(iθ) ≈ −1'));
    const metrics = el('div', 'pi-metrics');
    const metricData = [
      ['NUMERIC VALUE', `Re ${compactNumber(numeric.real)} · Im ${compactNumber(numeric.imag)}`],
      ['THETA', item.theta == null ? null : compactNumber(item.theta)],
      ['REFERENCE ERROR', item.reference_error == null ? null : compactNumber(item.reference_error)],
      ['EULER RESIDUAL', item.euler_residual == null ? null : compactNumber(item.euler_residual)],
      ['TREE SIZE', item.node_count == null ? null : `${displayValue(item.node_count)} nodes`],
      ['DEPTH', item.depth]
    ];
    metricData.forEach(([label, value]) => { if (value != null) { const metric = el('div', 'pi-metric'); metric.append(el('span', '', label), el('b', '', value)); metrics.append(metric); } });
    content.append(expressions, estimate, metrics);
    const treeDetails = el('details', 'source-details pi-tree-details');
    treeDetails.append(el('summary', '', 'Inspect expression tree encoding'));
    const treeCode = el('pre', 'lean-source');
    treeCode.append(el('code', '', `expression tree: ${displayValue(item.tree_hex, 'unavailable')}\nnegative argument: ${displayValue(item.negative_arg_hex, 'unavailable')}`));
    treeDetails.append(treeCode); content.append(treeDetails);
    if (item.method) content.append(el('p', 'pi-method', `METHOD · ${displayValue(item.method)}`));
    const proof = item.proof && typeof item.proof === 'object' ? item.proof : null;
    const proofArea = el('div', 'pi-proof');
    proofArea.append(el('p', 'detail-label', 'FORMAL PROJECTION RESULT'));
    if (proof) {
      const proofStatus = displayValue(proof.status, 'status unavailable');
      proofArea.append(el('p', `library-text ${proof.status === 'verified' ? '' : 'failed'}`, `Imaginary-component projection · ${proofStatus}. This does not establish a standalone real-valued π tree.`));
      if (typeof proof.source === 'string') appendLeanSource(proofArea, proof.source);
      else if (proof.source != null) proofArea.append(el('p', 'library-text', `Lean source: ${displayValue(proof.source, 'Source details unavailable.')}`));
      if (proof.source_sha256) proofArea.append(el('p', 'pi-method', `SOURCE SHA-256 · ${displayValue(proof.source_sha256)}`));
      if (proof.axioms != null) proofArea.append(el('p', 'pi-method', `AXIOMS · ${displayValue(proof.axioms)}`));
      if (proof.diagnostics != null) proofArea.append(el('p', 'library-text', `Diagnostics · ${displayValue(proof.diagnostics)}`));
    } else proofArea.append(el('p', 'no-proof', 'No Lean projection result is attached. The numeric angle relation is experimental evidence only.'));
    content.append(proofArea); card.append(lead, content); return card;
  }
  function renderPiDiscoveries(data) {
    const items = Array.isArray(data.items) ? data.items : [];
    const host = $('#pi-experiment-list'); host.replaceChildren();
    const total = Number.isFinite(Number(data.total)) ? Number(data.total) : items.length;
    $('#pi-experiment-count').textContent = `${format(total)} ${total === 1 ? 'RECORD' : 'RECORDS'}`;
    if (!items.length) {
      const empty = el('div', 'pi-empty');
      empty.append(el('strong', '', 'No π experiment record is indexed yet.'), el('p', '', 'When the branch-angle discovery artifact is available, its numerical trace and any scoped Lean projection result will appear here.'));
      host.append(empty); return;
    }
    items.forEach(item => host.append(renderPiRecord(item)));
  }
  async function loadPiDiscoveries() {
    const host = $('#pi-experiment-list'); host.setAttribute('aria-busy', 'true');
    try { renderPiDiscoveries(await api('/api/pi-discoveries')); }
    catch (error) { setError(host, error.message, loadPiDiscoveries); }
    finally { host.removeAttribute('aria-busy'); }
  }

  function structuredText(value, fallback = 'Details unavailable.') {
    if (value === undefined || value === null) return fallback;
    if (typeof value === 'string') return value;
    try { return JSON.stringify(value, null, 2); } catch { return displayValue(value, fallback); }
  }
  function renderConstant(item) {
    const proof = item.proof && typeof item.proof === 'object' ? item.proof : null;
    const verified = proof?.status === 'verified';
    const card = el('article', 'constant-card');
    const top = el('div', 'constant-card-top');
    const label = item.label === 'pi' ? 'π' : displayValue(item.label, 'Constant target');
    top.append(el('strong', 'constant-target', label), el('span', `constant-proof-state ${verified ? 'verified' : 'pending'}`, verified ? 'EXACT CONSTANT PROOF VERIFIED' : 'PENDING PROOF'));
    const meta = el('div', 'constant-meta');
    meta.append(el('span', '', `${displayValue(item.scope, 'exact_constant').replaceAll('_', ' ').toUpperCase()} · ${displayValue(item.method, 'derived construction').replaceAll('_', ' ')}`));
    const details = el('details', 'constant-details');
    details.append(el('summary', '', 'Inspect recipe, value & proof'));
    const body = el('div', 'constant-body');
    body.append(el('p', 'detail-label', 'DERIVED EXPRESSION'));
    body.append(el('pre', 'lean-source', displayValue(item.expression, 'Expression unavailable.')));
    const tree = el('details', 'source-details'); tree.append(el('summary', '', 'Expression tree encoding'));
    tree.append(el('pre', 'lean-source', displayValue(item.tree_hex, 'Tree encoding unavailable.'))); body.append(tree);
    const metrics = el('div', 'pi-metrics');
    if (item.depth != null) { const metric = el('div', 'pi-metric'); metric.append(el('span', '', 'DEPTH'), el('b', '', displayValue(item.depth))); metrics.append(metric); }
    if (item.node_count != null) { const metric = el('div', 'pi-metric'); metric.append(el('span', '', 'NODE COUNT'), el('b', '', displayValue(item.node_count))); metrics.append(metric); }
    if (metrics.childNodes.length) body.append(metrics);
    body.append(el('p', 'detail-label', 'RAW COMPUTED VALUE · NUMERICAL ONLY'));
    body.append(el('pre', 'lean-source', structuredText(item.numeric_value, 'No numeric value was returned.')));
    if (item.numerical_warning) body.append(el('p', 'constant-warning', displayValue(item.numerical_warning)));
    body.append(el('p', 'detail-label', 'EXACT-CONSTANT PROOF'));
    if (proof) {
      body.append(el('p', `library-text ${verified ? '' : 'failed'}`, `Proof status: ${displayValue(proof.status, 'pending')}${verified ? ' · scoped to exact_constant' : ' · the numeric value does not establish the target'}`));
      if (typeof proof.source === 'string') appendLeanSource(body, proof.source);
      else if (proof.source != null) body.append(el('p', 'library-text', `Lean source: ${displayValue(proof.source)}`));
      if (proof.source_sha256) body.append(el('p', 'pi-method', `SOURCE SHA-256 · ${displayValue(proof.source_sha256)}`));
      if (proof.axioms != null) body.append(el('p', 'pi-method', `AXIOMS · ${displayValue(proof.axioms)}`));
      if (proof.diagnostics != null) body.append(el('p', 'library-text', `Diagnostics · ${displayValue(proof.diagnostics)}`));
    } else body.append(el('p', 'no-proof', 'No exact-constant proof is attached yet. This recipe remains pending; its numeric approximation does not make it an exact value.'));
    details.append(body); card.append(top, meta, details); return card;
  }
  function renderConstants(data) {
    const items = Array.isArray(data.items) ? data.items : [];
    const host = $('#constants-list'); host.replaceChildren();
    const total = Number.isFinite(Number(data.total)) ? Number(data.total) : items.length;
    $('#constants-count').textContent = `${format(total)} ${total === 1 ? 'CONSTRUCTION' : 'CONSTRUCTIONS'}`;
    if (!items.length) {
      const empty = el('div', 'pi-empty');
      empty.append(el('strong', '', 'No constructed constants are indexed yet.'), el('p', '', 'Derived recipes will appear here as they become available, with numeric traces and proof status kept separate.'));
      host.append(empty); return;
    }
    items.forEach(item => host.append(renderConstant(item)));
  }
  async function loadConstants() {
    const host = $('#constants-list'); host.setAttribute('aria-busy', 'true');
    try { renderConstants(await api('/api/constants')); }
    catch (error) { setError(host, error.message, loadConstants); }
    finally { host.removeAttribute('aria-busy'); }
  }

  async function loadMathWorkbench() {
    const host = $('#function-list');
    try {
      const data = await api('/api/math-workbench'); host.replaceChildren();
      for (const item of data.recipes || []) {
        const card = el('article', 'constant-card');
        const verified = item.proof && item.proof.status === 'verified';
        const titles = { negation: '−x', addition: 'x + y', subtraction: 'x − y', multiplication: 'x × y',
          positive_multiplication: 'x × y', positive_reciprocal: '1 / x', positive_division: 'x / y', exponential: 'exp(x)', logarithm: 'ln(x)', ix: 'i × x', sin: 'sin(x)', cos: 'cos(x)' };
        card.append(el('strong', 'function-target', titles[item.label] || item.target),
          el('p', `constant-proof-state ${verified ? 'verified' : 'pending'}`, verified ? 'LEAN VERIFIED · DEFINED & EQUAL' : 'PROOF PENDING'),
          el('p', 'constant-meta', item.domain),
          el('p', 'constant-meta', `${format(item.node_count)} nodes · depth ${item.depth}`));
        if (item.proof) {
          const detail = el('details', 'constant-details'); detail.append(el('summary', '', 'Inspect certificate'));
          const body = el('div', 'constant-body');
          body.append(el('p', 'library-text', `Status: ${item.proof.status}`));
          appendLeanSource(body, item.proof.source);
          body.append(el('p', 'pi-method', `AXIOMS · ${displayValue(item.proof.axioms)}`));
          detail.append(body); card.append(detail);
        }
        host.append(card);
      }
      const tests = $('#benchmark-list'); tests.replaceChildren();
      if (data.benchmarks) {
        tests.append(el('h3', 'benchmark-heading', 'Structured benchmark evidence'));
        const grid = el('div', 'benchmark-grid');
        for (const item of data.benchmarks.items || []) {
          const row = el('article', 'benchmark-card');
          row.append(el('strong', '', item.title), el('span', 'benchmark-status', String(item.status || 'pending').replaceAll('_', ' ').toUpperCase()),
            el('p', '', item.domain));
          if (item.reason) row.append(el('p', '', item.reason));
          const evidence = item.evidence || {};
          if (evidence.samples_requested != null) row.append(el('p', 'constant-meta', `${evidence.samples_evaluated || 0} / ${evidence.samples_requested} samples evaluated · ${evidence.samples_skipped || 0} skipped`));
          grid.append(row);
        }
        tests.append(grid);
        const detail = el('details', 'constant-details'); detail.append(el('summary', '', 'Inspect sampled results & open milestones'));
        detail.append(el('pre', 'lean-source benchmark-source', JSON.stringify(data.benchmarks, null, 2))); tests.append(detail);
      } else tests.append(el('p', 'constant-meta', 'Structured benchmark run pending.'));
    } catch (error) { setError(host, error.message, loadMathWorkbench); }
  }

  const conjectureStatuses = ['numerical_candidate', 'verified', 'unproven', 'counterexample', 'unavailable', 'timeout', 'error'];
  const statusLabel = status => ({ numerical_candidate: 'NUMERICAL CANDIDATE', verified: 'LEAN VERIFIED', unproven: 'UNPROVEN', counterexample: 'COUNTEREXAMPLE', unavailable: 'UNAVAILABLE', timeout: 'TIMEOUT', error: 'ERROR' })[status] || 'STATUS UNKNOWN';
  function displayValue(value, fallback = '—') {
    if (value === undefined || value === null || value === '') return fallback;
    if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') return String(value);
    if (Array.isArray(value)) return value.map(v => displayValue(v, '')).filter(Boolean).join(', ') || fallback;
    const label = value.label ?? value.name ?? value.id ?? value.text;
    return typeof label === 'string' || typeof label === 'number' ? String(label) : fallback;
  }
  function renderConjectureCounts(counts) {
    const host = $('#conjecture-counts'); host.replaceChildren();
    const allTotal = Object.values(counts).reduce((sum, value) => sum + (Number.isFinite(Number(value)) ? Number(value) : 0), 0);
    const all = el('button', `count-chip${$('#conjecture-status').value === 'all' ? ' active' : ''}`);
    all.type = 'button'; all.append(el('span', '', 'ALL'), el('b', '', format(allTotal || conjectureState.total))); all.addEventListener('click', () => setConjectureStatus('all')); host.append(all);
    conjectureStatuses.forEach(status => {
      const chip = el('button', `count-chip status-${status}${$('#conjecture-status').value === status ? ' active' : ''}`);
      chip.type = 'button'; chip.append(el('span', '', statusLabel(status)), el('b', '', format(counts[status] ?? 0)));
      chip.addEventListener('click', () => setConjectureStatus(status)); host.append(chip);
    });
  }
  function setConjectureStatus(status) { $('#conjecture-status').value = status; conjectureState.offset = 0; loadConjectures(); }
  function appendConjectureMetric(host, label, value) {
    if (value === undefined || value === null || value === '') return;
    const metric = el('div', 'conjecture-metric'); metric.append(el('span', '', label), el('b', '', displayValue(value))); host.append(metric);
  }
  function renderConjecture(item, fullRecord = false) {
    const card = el('article', 'conjecture-card');
    const head = el('div', 'conjecture-card-head');
    const id = displayValue(item.id, 'Conjecture');
    const status = typeof item.status === 'string' ? item.status : '';
    head.append(el('span', 'conjecture-id', id));
    const headBadges = el('span', 'conjecture-badges');
    if (item.novelty === 'known_rewrite') headBadges.append(el('span', 'novelty-tag', 'KNOWN SIMPLIFICATION'));
    headBadges.append(el('span', `evidence-tag ${status === 'verified' ? 'verified' : status === 'numerical_candidate' ? 'numerical' : 'queue-status status-' + (conjectureStatuses.includes(status) ? status : 'unproven')}`, statusLabel(status)));
    head.append(headBadges);
    const equation = el('div', 'conjecture-equation');
    equation.append(el('div', 'conjecture-side', displayValue(item.lhs_expression ?? item.lhs_pretty, item.lhs_tree_hex ? `Tree ${item.lhs_tree_hex}` : 'Left expression unavailable.')),
      el('span', 'conjecture-equals', '='),
      el('div', 'conjecture-side', displayValue(item.rhs_expression ?? item.rhs_pretty, item.rhs_tree_hex ? `Tree ${item.rhs_tree_hex}` : 'Right expression unavailable.')));
    if (item.novelty === 'known_rewrite' && (item.normal_form_lhs != null || item.normal_form_rhs != null)) {
      const normal = el('div', 'normal-form-line');
      normal.append(el('span', '', 'NORMAL FORM'), el('code', '', `${displayValue(item.normal_form_lhs, '—')} = ${displayValue(item.normal_form_rhs, '—')}`));
      card.append(head, equation, normal);
    }
    const meta = el('div', 'conjecture-meta');
    meta.append(el('span', '', `DOMAIN · ${displayValue(item.domain, 'Not specified')}`));
    if (item.created_at) meta.append(el('span', '', `ADDED · ${displayValue(item.created_at)}`));
    const disclosure = el('details', 'conjecture-details');
    disclosure.open = fullRecord;
    const summary = el('summary', '', 'Evidence, assumptions & proof record');
    const body = el('div', 'conjecture-detail-body');
    if (item.novelty === 'known_rewrite' && item.reason) {
      body.append(el('p', 'detail-label', 'WHY THIS IS KNOWN'));
      body.append(el('p', 'library-text', displayValue(item.reason, 'A rewrite rule explains this relationship.')));
    }
    const evidence = item.evidence && typeof item.evidence === 'object' ? item.evidence : {};
    body.append(el('p', 'detail-label', 'EVIDENCE'));
    const metrics = el('div', 'conjecture-metrics');
    appendConjectureMetric(metrics, 'DISCOVERY SAMPLES', evidence.discovery_samples);
    appendConjectureMetric(metrics, 'HOLDOUT SAMPLES', evidence.holdout_samples);
    appendConjectureMetric(metrics, 'MAX RELATIVE ERROR', evidence.max_relative_error);
    if (evidence.sample_count != null) appendConjectureMetric(metrics, 'SAMPLE COUNT', evidence.sample_count);
    if (metrics.childNodes.length) body.append(metrics); else body.append(el('p', 'library-text', 'No numerical evidence details were returned.'));
    if (evidence.witness != null) {
      body.append(el('p', 'detail-label', 'WITNESS'));
      let witnessText = displayValue(evidence.witness, 'Witness details unavailable.');
      if (typeof evidence.witness === 'object') { try { witnessText = JSON.stringify(evidence.witness, null, 2); } catch { /* Keep the safe display fallback. */ } }
      body.append(el('pre', 'lean-source', witnessText));
    }
    const proofRecord = item.proof ?? item.currentProofResult;
    const assumptions = evidence.assumptions ?? item.assumptions ?? (proofRecord && proofRecord.assumptions) ?? domainAssumption(item.domain);
    if (assumptions != null && !(Array.isArray(assumptions) && !assumptions.length)) {
      body.append(el('p', 'detail-label', 'ASSUMPTIONS'));
      (Array.isArray(assumptions) ? assumptions : [assumptions]).forEach(a => body.append(el('p', 'assumption', typeof a === 'string' ? a : displayValue(a, 'Assumption details unavailable.'))));
    }
    body.append(el('p', 'detail-label', 'EXPRESSIONS & TREE DATA'));
    const sides = [['LEFT', item.lhs_expression ?? item.lhs_pretty, item.lhs_tree_hex, item.lhs_depth, item.lhs_node_count, item.lhs_tree], ['RIGHT', item.rhs_expression ?? item.rhs_pretty, item.rhs_tree_hex, item.rhs_depth, item.rhs_node_count, item.rhs_tree]];
    sides.forEach(([label, expression, treeHex, depth, nodes, tree]) => {
      const details = el('details', 'source-details'); const labelNode = el('summary', '', `${label} SIDE · ${depth == null ? 'depth —' : `depth ${displayValue(depth)}`} · ${nodes == null ? 'nodes —' : `${displayValue(nodes)} nodes`}`);
      const pre = el('pre', 'lean-source');
      let treeText = ''; if (tree != null) { try { treeText = typeof tree === 'string' ? tree : JSON.stringify(tree, null, 2); } catch { treeText = ''; } }
      pre.append(el('code', '', displayValue(expression, treeHex ? `Tree hex: ${displayValue(treeHex)}` : treeText || 'Expression unavailable.')));
      details.append(labelNode, pre); body.append(details);
    });
    if (proofRecord && typeof proofRecord === 'object') {
      const proof = proofRecord;
      body.append(el('p', 'detail-label', 'PROOF RESULT'));
      const proofStatus = displayValue(proof.status, 'Proof result recorded');
      body.append(el('p', `library-text ${proof.status && proof.status !== 'verified' ? 'failed' : ''}`, `${proofStatus}${proof.domain ? ` · ${displayValue(proof.domain)}` : ''}${proof.diagnostics ? ` · ${displayValue(proof.diagnostics)}` : ''}`));
      appendLeanSource(body, proof.source || proof.lean_source);
      appendObligations(body, proof);
      if (proof.assumptions && !assumptions) (Array.isArray(proof.assumptions) ? proof.assumptions : [proof.assumptions]).forEach(a => body.append(el('p', 'assumption', displayValue(a))));
    } else body.append(el('p', 'no-proof', status === 'verified' ? 'This record is marked verified for its stated domain; detailed proof content was not returned.' : 'No Lean proof is attached. Numerical agreement remains a conjecture.'));
    const provenance = item.provenance && typeof item.provenance === 'object' ? item.provenance : {};
    const hashes = provenance.seed_source_sha256;
    if (hashes || provenance.method) {
      body.append(el('p', 'detail-label', 'PROVENANCE'));
      if (provenance.method) body.append(el('p', 'library-text', `Method: ${displayValue(provenance.method)}`));
      if (hashes) body.append(el('p', 'library-text', `Seed source SHA-256: ${displayValue(hashes)}`));
    }
    disclosure.append(summary, body);
    if (!fullRecord && item.id != null) disclosure.addEventListener('toggle', async () => {
      if (!disclosure.open || disclosure.dataset.loading === 'true') return;
      const key = String(item.id);
      if (conjectureState.details.has(key)) { card.replaceWith(renderConjecture(conjectureState.details.get(key), true)); return; }
      disclosure.dataset.loading = 'true'; body.prepend(el('p', 'loading-line', 'Loading full record…'));
      try {
        const detail = await api(`/api/conjectures/${encodeURIComponent(key)}`);
        conjectureState.details.set(key, detail);
        if (disclosure.open && card.isConnected) card.replaceWith(renderConjecture(detail, true));
      } catch (error) {
        const loading = body.querySelector('.loading-line'); if (loading) loading.textContent = `Full record unavailable: ${error.message}`;
        disclosure.dataset.loading = 'false';
      }
    });
    if (item.novelty === 'known_rewrite' && (item.normal_form_lhs != null || item.normal_form_rhs != null)) card.append(meta, disclosure);
    else card.append(head, equation, meta, disclosure);
    return card;
  }
  function renderConjectures(data) {
    const items = Array.isArray(data.items) ? data.items : [];
    conjectureState.total = Number.isFinite(Number(data.total)) ? Number(data.total) : items.length;
    conjectureState.counts = data.counts && typeof data.counts === 'object' ? data.counts : {};
    const hiddenKnown = Number.isFinite(Number(data.hidden_known_rewrites)) ? Number(data.hidden_known_rewrites) : 0;
    $('#hidden-known-note').textContent = hiddenKnown > 0 && !$('#show-known-rewrites').checked
      ? `${format(hiddenKnown)} known simplifications hidden · enable “Show known simplifications” to inspect them.`
      : '';
    const host = $('#conjecture-list'); host.replaceChildren();
    $('#conjecture-count').textContent = `${format(conjectureState.total)} CONJECTURES`;
    const pages = Math.ceil(conjectureState.total / conjectureState.limit);
    $('#conjecture-page-label').textContent = `${conjectureState.total ? Math.floor(conjectureState.offset / conjectureState.limit) + 1 : 0} / ${pages}`;
    $('#conjecture-prev').disabled = conjectureState.offset <= 0;
    $('#conjecture-next').disabled = conjectureState.offset + items.length >= conjectureState.total;
    renderConjectureCounts(conjectureState.counts);
    if (!items.length) {
      const empty = el('div', 'conjecture-empty');
      const defaultView = $('#conjecture-status').value === 'all' && !$('#conjecture-search').value.trim() && !$('#show-known-rewrites').checked;
      empty.append(el('strong', '', defaultView ? 'No unexplained relationships yet' : 'No matching relationships'));
      empty.append(el('p', '', defaultView
        ? `${format(hiddenKnown)} known simplifications are hidden. Turn on “Show known simplifications” to inspect them, or search expressions, domains, and IDs.`
        : 'Try a different search term or status filter to explore the relationship queue.'));
      host.append(empty); return;
    }
    items.forEach(item => host.append(renderConjecture(item)));
  }
  async function loadConjectures() {
    const host = $('#conjecture-list'); const request = ++conjectureState.request;
    host.setAttribute('aria-busy', 'true');
    const params = new URLSearchParams({ status: $('#conjecture-status').value, novelty: $('#show-known-rewrites').checked ? 'all' : 'unexplained', q: $('#conjecture-search').value.trim(), limit: String(conjectureState.limit), offset: String(conjectureState.offset) });
    try {
      const data = await api(`/api/conjectures?${params}`);
      if (state.domainsReady) await state.domainsReady;
      if (request === conjectureState.request) renderConjectures(data);
    }
    catch (error) { if (request === conjectureState.request) setError(host, error.message, loadConjectures); }
    finally { if (request === conjectureState.request) host.removeAttribute('aria-busy'); }
  }

  let searchTimer, conjectureSearchTimer;
  $('#calculator-form').addEventListener('submit', async event => {
    event.preventDefault(); const host = $('#calculator-result');
    const button = event.currentTarget.querySelector('button'); button.disabled = true;
    host.textContent = 'Evaluating the EML expression…';
    const params = new URLSearchParams({ operation: $('#calculator-operation').value,
      x: $('#calculator-x').value, y: $('#calculator-y').value });
    try {
      const result = await api(`/api/calculate?${params}`); host.replaceChildren();
      const v = result.numeric_value;
      const display = v ? (v.imag === 0 ? String(v.real) : `${v.real} ${v.imag < 0 ? '−' : '+'} ${Math.abs(v.imag)}i`) : 'Numerical evaluation inconclusive';
      host.append(el('strong', '', display),
        el('p', '', `Function proof: ${result.function_proof_status} · ${result.domain}`),
        el('p', '', result.note));
    } catch (error) { host.textContent = `Evaluation unavailable: ${error.message}. Check the displayed recipe domain.`; }
    finally { button.disabled = false; }
  });
  $('#conjecture-filter-form').addEventListener('submit', event => { event.preventDefault(); conjectureState.offset = 0; loadConjectures(); });
  $('#conjecture-search').addEventListener('input', () => { clearTimeout(conjectureSearchTimer); conjectureSearchTimer = setTimeout(() => { conjectureState.offset = 0; loadConjectures(); }, 220); });
  $('#conjecture-status').addEventListener('change', () => { conjectureState.offset = 0; loadConjectures(); });
  $('#show-known-rewrites').addEventListener('change', () => { conjectureState.offset = 0; loadConjectures(); });
  $('#conjecture-prev').addEventListener('click', () => { conjectureState.offset = Math.max(0, conjectureState.offset - conjectureState.limit); loadConjectures(); });
  $('#conjecture-next').addEventListener('click', () => { if (conjectureState.offset + conjectureState.limit < conjectureState.total) { conjectureState.offset += conjectureState.limit; loadConjectures(); } });
  $('#filter-form').addEventListener('submit', event => { event.preventDefault(); state.offset = 0; loadRecords(); });
  $('#search-input').addEventListener('input', () => { clearTimeout(searchTimer); searchTimer = setTimeout(() => { state.offset = 0; loadRecords(); }, 220); });
  ['named-filter', 'proof-filter', 'sort-filter'].forEach(id => $(`#${id}`).addEventListener('change', () => { state.offset = 0; loadRecords(); }));
  $('#prev-page').addEventListener('click', () => { state.offset = Math.max(0, state.offset - state.limit); loadRecords(); });
  $('#next-page').addEventListener('click', () => { if (state.offset + state.limit < state.total) { state.offset += state.limit; loadRecords(); } });
  $('[data-proof-link]').addEventListener('click', () => { $('#proof-filter').value = 'unverified'; state.offset = 0; loadRecords(); });

  function showToast(message) { const toast = $('#toast'); toast.textContent = message; toast.classList.add('visible'); setTimeout(() => toast.classList.remove('visible'), 1900); }
  state.domainsReady = loadDomains();
  Promise.all([loadOverview(), loadRecords(), loadProofLibrary(), loadConjectures(), loadPiDiscoveries(), loadConstants(), loadMathWorkbench(), state.domainsReady]);
})();
