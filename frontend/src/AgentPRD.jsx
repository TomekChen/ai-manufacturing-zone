import React, { useState, useCallback, useRef } from 'react';
import { MarkdownView } from './AdminPRD';
import { readError } from './api';
import ShowcasePicker, { DemoSlot, AgentBoundary } from './Showcase';


/* ===== 售前方案师 · 公开在线体验弹窗（A1 曳光弹，A2 接入注册表） =====
   与后台版 AdminPRD 同一引擎；端点取自智能体注册表（agent.endpoint），
   无需管理员登录，按 IP 限流（每 IP 每小时 5 次）。说明文字 ≥14px，输入区加大。
   A12：「先看示例」用同一套 MarkdownView 渲染整份方案，默认只露目录 + 前两节。
   A13：示例改在独立浮层里看（点「看示例」当场出结果，不用往下滚）；
        渲染 JSX 只有一份，由 Showcase 的 DemoSlot 决定放浮层还是放原位。 */

const MODE_LABEL = { guide: '引导', normalize: '规范化' };

/** 示例方案默认折叠：露出全文章节目录 + 前两节正文，其余点「展开全文」再看。 */
function prdCut(md) {
  const lines = (md || '').split('\n');
  let h2 = 0, cut = lines.length;
  const toc = [];
  lines.forEach((l, i) => {
    if (!/^##\s/.test(l)) return;
    h2 += 1;
    toc.push(l.replace(/^##\s+/, ''));
    if (h2 === 3) cut = i;
  });
  return { head: lines.slice(0, cut).join('\n'), toc, folded: cut < lines.length };
}

export default function AgentPRD({ agent, onClose }) {
  const [company, setCompany] = useState('');
  const [industry, setIndustry] = useState('');
  const [business, setBusiness] = useState('');
  const [mode, setMode] = useState('guide');
  const [raw, setRaw] = useState('');
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState('');
  const [result, setResult] = useState(null);
  const [saved, setSaved] = useState(null); // {id, version} 方案会话已存档状态（A4-T1）
  const savedRef = useRef(null); // 保存 session_id 跨多次生成（ref 防闭包陈旧）
  const [history, setHistory] = useState(null); // 会话全部版本（T2 回放用）
  const [viewV, setViewV] = useState(0); // 当前展示的版本号（0=未指定）
  const [demo, setDemo] = useState(null);
  const [fillTip, setFillTip] = useState('');
  const [expandDemo, setExpandDemo] = useState(false); // 示例全文是否展开

  // A2：端点来自注册表，而非硬编码；老 agent 对象缺 endpoint 时回退
  const endpoint = (agent && agent.endpoint) || '/api/agents/prd-advisor/run';

  // A12/A13 示例：快照只喂给下面的方案渲染，不覆盖客户自己跑过的结果；
  // 会话的版本条/存档标记保留，靠 !demo 判断在示例浮层里不显示，关掉示例还能看到自己的。
  const showDemo = (row) => { setErr(''); setFillTip(''); setExpandDemo(false); setDemo(row); };
  const useDemo = (row) => {
    const p = row.input || {};
    setCompany(String(p.company || ''));
    setIndustry(String(p.industry || ''));
    setBusiness(String(p.business || ''));
    if (MODE_LABEL[p.mode]) setMode(p.mode);
    setRaw(String(p.raw_requirements || ''));
    setFillTip('示例客户信息已填入，点「生成 PRD」即可自己跑一遍');
  };

  const generate = useCallback(async () => {
    setErr('');
    setLoading(true);
    setResult(null);
    setDemo(null); setFillTip(''); setExpandDemo(false);
    setSaved(null);
    setHistory(null);
    setViewV(0);
    const inputs = { company, industry, business, mode, raw_requirements: raw };
    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inputs),
      });
      if (!res.ok) { setErr(await readError(res)); return; }
      const data = await res.json();
      // A2 起统一契约 {ok, agent_id, result, refs, confidence}；PRD 明细在 result 里
      // 兼容旧扁平返回（A1 缓存的页面拿到旧结构也能渲染）
      const prdResult = data.result && typeof data.result === 'object' ? data.result : data;
      setResult(prdResult);
      // 生成成功即存档：同一弹窗内多次生成 = 同一会话的多个版本（旧版永不覆盖）
      try {
        const sv = await fetch('/api/prd-sessions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: savedRef.current?.id, inputs, result: prdResult }),
        });
        if (sv.ok) {
          const sd = await sv.json();
          if (sd.ok) {
            savedRef.current = { id: sd.session_id, version: sd.version };
            setViewV(sd.version);
            // 拉取会话全量版本，驱动历史版本条
            const hr = await fetch('/api/prd-sessions/' + sd.session_id);
            if (hr.ok) setHistory(await hr.json());
          }
        }
      } catch { /* 存档失败不影响看结果 */ }
      setSaved(savedRef.current);
    } catch (e) {
      setErr('网络错误：' + (e.message || e));
    } finally {
      setLoading(false);
    }
  }, [company, industry, business, mode, raw, endpoint]);

  const copyPrd = useCallback(async () => {
    if (!result?.prd) return;
    try { await navigator.clipboard.writeText(result.prd); }
    catch {
      const ta = document.createElement('textarea');
      ta.value = result.prd; document.body.appendChild(ta); ta.select();
      document.execCommand('copy'); document.body.removeChild(ta);
    }
  }, [result]);

  const downloadPrd = useCallback(() => {
    if (!result?.prd) return;
    const blob = new Blob([result.prd], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${(company || '客户').replace(/[\\/:*?"<>|]/g, '')}-AI智能体平台PRD.md`;
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, [result, company]);

  // 分享：复制只读链接（收链接的人无需登录即可看全部版本，最新在前）
  const copyShareLink = useCallback(async () => {
    if (!saved?.id) return;
    const link = `${location.origin}/s/${saved.id}`;
    try { await navigator.clipboard.writeText(link); }
    catch {
      const ta = document.createElement('textarea');
      ta.value = link; document.body.appendChild(ta); ta.select();
      document.execCommand('copy'); document.body.removeChild(ta);
    }
    const btn = document.getElementById('agent-prd-share-btn');
    if (btn) { const old = btn.textContent; btn.textContent = '已复制 ✓'; setTimeout(() => { btn.textContent = old; }, 1600); }
  }, [saved]);

  const canSubmit = company.trim() && business.trim().length >= 5 && !loading;

  // 示例态读快照、非示例态读客户自己跑过的结果；渲染 JSX 只有一份
  const view = (demo ? demo.output : result) || {};

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-xl agent-prd-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{agent?.emoji || '🧭'} {agent?.name || '售前方案师'} · 在线体验</h3>
          <button className="icon-btn" onClick={onClose} aria-label="关闭">✕</button>
        </div>
        <div className="agent-prd-body">
          <div className="prd-intro">
            <div className="prd-intro-sub">
              {agent?.desc || '填写客户公司与业务信息，一键生成一份面向该客户的《AI 智能体平台功能需求 PRD》。'}
              生成前会自动检索知识库做行业接地（当前知识库越充实，产出越专业）。
            </div>
          </div>

          <div className="prd-form">
            <ShowcasePicker agentId={agent?.id} active={demo?.label} onShow={showDemo} onUse={useDemo} />
            <div className="prd-field">
              <label>公司名称 <span className="prd-req">*</span></label>
              <input value={company} maxLength={60} placeholder="例如：某某精密制造股份有限公司"
                     onChange={e => setCompany(e.target.value)} />
            </div>
            <div className="prd-field">
              <label>所属行业 <span className="prd-opt">（选填，留空则从业务描述推断）</span></label>
              <input value={industry} maxLength={40} placeholder="例如：汽车零部件 / 3C 电子 / 装备制造"
                     onChange={e => setIndustry(e.target.value)} />
            </div>
            <div className="prd-field">
              <label>业务介绍 <span className="prd-req">*</span></label>
              <textarea value={business} maxLength={4000} rows={4}
                        placeholder="客户主营什么、规模、现有系统（ERP/MES/PLM…）、想解决的核心问题等，越具体越好。"
                        onChange={e => setBusiness(e.target.value)} />
              <div className="prd-count">{business.length}/4000</div>
            </div>

            <div className="prd-field">
              <label>生成模式</label>
              <div className="prd-modes">
                <label className={`prd-mode ${mode === 'guide' ? 'active' : ''}`}>
                  <input type="radio" name="agent-prd-mode" value="guide" checked={mode === 'guide'}
                         onChange={() => setMode('guide')} />
                  <span className="prd-mode-name">引导模式</span>
                  <span className="prd-mode-desc">客户还不太清楚要什么，先给一版完整方案草稿 + 待澄清问题</span>
                </label>
                <label className={`prd-mode ${mode === 'normalize' ? 'active' : ''}`}>
                  <input type="radio" name="agent-prd-mode" value="normalize" checked={mode === 'normalize'}
                         onChange={() => setMode('normalize')} />
                  <span className="prd-mode-name">规范化模式</span>
                  <span className="prd-mode-desc">客户已给原始需求，整理成规范 PRD 并标注缺口/歧义</span>
                </label>
              </div>
            </div>

            {mode === 'normalize' && (
              <div className="prd-field">
                <label>客户原始需求 <span className="prd-req">*</span></label>
                <textarea value={raw} maxLength={6000} rows={5}
                          placeholder="把客户口述/微信/邮件里的需求原样贴进来，越全越好。"
                          onChange={e => setRaw(e.target.value)} />
                <div className="prd-count">{raw.length}/6000</div>
              </div>
            )}

            <div className="prd-actions">
              <button className="btn btn-primary" onClick={generate} disabled={!canSubmit}>
                {loading ? '正在生成（约 15–40 秒）…' : '生成 PRD'}
              </button>
              {result && !demo && (
                <>
                  <button className="btn btn-ghost" onClick={copyPrd}>复制全文</button>
                  <button className="btn btn-ghost" onClick={downloadPrd}>下载 .md</button>
                  {saved && (
                    <button id="agent-prd-share-btn" className="btn btn-ghost" onClick={copyShareLink}
                            title="复制只读链接，发给同事/客户即可查看本会话全部版本">
                      分享会话链接
                    </button>
                  )}
                </>
              )}
            </div>
            {fillTip && <div style={{ margin: '8px 0', fontSize: 13, color: '#0369a1' }}>{fillTip}</div>}
            {loading && <div className="prd-loading"><span className="prd-spinner" /> AI 正在撰写方案，请稍候…</div>}
            {err && <div className="prd-err">{err}</div>}
          </div>

          {(demo || result) && (
            <DemoSlot demo={demo} title={agent?.name || '售前方案师'}
                      onClose={() => setDemo(null)}
                      onUse={() => { useDemo(demo); setDemo(null); }}>
            <div className="prd-result">
              {!demo && history && history.versions && history.versions.length > 0 && (
                <div className="prd-version-bar">
                  <span className="prd-version-label">历史版本</span>
                  {history.versions.map(v => (
                    <button key={v.no}
                            className={`prd-ver-chip ${viewV === v.no ? 'active' : ''}`}
                            title={`回放第 ${v.no} 版（${v.ts}）`}
                            onClick={() => { setViewV(v.no); setResult(v.result); }}>
                      v{v.no}
                    </button>
                  ))}
                  {viewV !== saved?.version && (
                    <span className="prd-version-hint">正在回放 v{viewV}，非最新版</span>
                  )}
                </div>
              )}
              <div className="prd-result-bar">
                <span className={`prd-badge ${view.grounded ? 'ok' : 'muted'}`}>
                  {view.grounded ? `已接地知识库 ${view.hits} 条` : '未接地（知识库无相关命中）'}
                </span>
                <span className="prd-badge muted">模式：{MODE_LABEL[view.mode] || view.mode || '—'}</span>
                <span className="prd-badge muted">模型：{view.model}</span>
                {!demo && saved && (
                  <span className="prd-badge ok" title="本次会话已存档，旧版本不会被覆盖">
                    已存档 v{saved.version}
                  </span>
                )}
              </div>
              <AgentBoundary text={agent?.boundary} />
              {view.sources && view.sources.length > 0 && (
                <div className="prd-sources">
                  参考来源：
                  {view.sources.map((s, i) => (
                    <span key={i} className="prd-src">
                      {s.url ? <a href={s.url} target="_blank" rel="noreferrer">{s.title}</a> : s.title}
                    </span>
                  ))}
                </div>
              )}
              {(() => {
                if (!demo || expandDemo) {
                  return (
                    <>
                      <MarkdownView text={view.prd} />
                      {demo && (
                        <button className="btn btn-ghost btn-sm" style={{ marginTop: 8 }}
                                onClick={() => setExpandDemo(false)}>收起方案</button>
                      )}
                    </>
                  );
                }
                const { head, toc, folded } = prdCut(view.prd);
                return (
                  <>
                    {toc.length > 0 && (
                      <div className="prd-sources">
                        方案目录（共 {toc.length} 节）：{toc.join(' / ')}
                      </div>
                    )}
                    <MarkdownView text={head} />
                    {folded && (
                      <button className="btn btn-ghost btn-sm" style={{ marginTop: 8 }}
                              onClick={() => setExpandDemo(true)}>
                        展开全文（约 {(view.prd || '').length} 字）
                      </button>
                    )}
                  </>
                );
              })()}
            </div>
            </DemoSlot>
          )}
        </div>
      </div>
    </div>
  );
}
