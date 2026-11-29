import React, { useState, useCallback } from 'react';
import { readError } from './api';
import ShowcasePicker, { DemoSlot, AgentBoundary } from './Showcase';

/* ===== 订单机器人 · 公开在线体验弹窗（A7 第三个上线智能体） =====
   粘贴订单原文（邮件/网页询盘/聊天记录）→ 后端抽成结构化工单。
   ui=order 的智能体走本弹窗（main.jsx 按 agent.ui 分流）。
   A12：输入框上方「先看示例」，示例结果复用本弹窗自己的工单渲染。
   A13：示例改在独立浮层里看（点「看示例」当场出结果，不用往下滚），
   渲染 JSX 只有一份，由 Showcase 的 DemoSlot 决定放浮层还是放原位。 */

/* 后端 missing 里放的是工单 JSON 的英文字段名（契约不变），给客户看要翻成中文标签 */
const FIELD_CN = {
  order_no: '订单号', customer: '客户', contact: '联系人/方式',
  delivery_date: '交货日期', products: '产品明细', notes: '备注',
};

export default function AgentOrder({ agent, onClose }) {
  const [text, setText] = useState('');
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState('');
  const [result, setResult] = useState(null);
  const [approvalMsg, setApprovalMsg] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [demo, setDemo] = useState(null); // 正在查看的示例（null=客户自己跑的结果）
  const [fillTip, setFillTip] = useState('');

  const endpoint = (agent && agent.endpoint) || '/api/agents/order-catcher/run';

  // A12/A13 示例：快照只喂给下面的工单渲染，不覆盖客户自己跑过的结果（关掉示例还能看到自己的）
  const showDemo = (row) => {
    setErr(''); setFillTip(''); setDemo(row);
  };
  const useDemo = (row) => {
    setText(String((row.input || {}).text || ''));
    setFillTip('示例原文已填入，点「抽取工单」即可自己跑一遍');
  };

  const extract = useCallback(async () => {
    const t = text.trim();
    if (!t || loading) return;
    setErr(''); setLoading(true); setResult(null); setDemo(null); setFillTip('');
    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: t }),
      });
      if (!res.ok) { setErr(await readError(res)); return; }
      const data = await res.json();
      // A2 统一契约 {ok, agent_id, result, refs, confidence}：明细在 result 里，confidence 在外层，合进来展示
      const inner = data.result && typeof data.result === 'object' ? data.result : data;
      setResult({ ...inner, confidence: data.confidence !== undefined ? data.confidence : inner.confidence });
    } catch (e) {
      setErr('网络错误：' + (e.message || e));
    } finally {
      setLoading(false);
    }
  }, [text, loading, endpoint]);

  // A10 审批留痕：AI 工单先审后用——原始入参提交后端跑一遍并落 pending 审批单
  const submitApproval = async () => {
    if (submitting) return;
    setSubmitting(true); setApprovalMsg('');
    try {
      const res = await fetch('/api/approvals', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ agent_id: agent?.id || 'order-catcher', payload: { text } }),
      });
      if (!res.ok) { setApprovalMsg('提交失败：' + await readError(res)); return; }
      const d = await res.json();
      setApprovalMsg(`已提交人工审批（编号 ${d.id}），管理后台「审批留痕」可跟进`);
    } catch (e) {
      setApprovalMsg('网络错误：' + (e.message || e));
    } finally {
      setSubmitting(false);
    }
  };

  const order = (demo ? demo.output : result) || {};
  const confidence = demo ? demo.confidence : result?.confidence;
  const products = order.products || [];
  const missing = order.missing || [];
  const fieldRow = (label, value) => (
    <div className="prd-field" style={{ marginBottom: 8 }}>
      <label style={{ marginBottom: 2 }}>{label}</label>
      <div style={{ fontSize: 14 }}>{value || <span style={{ opacity: 0.5 }}>（未提供）</span>}</div>
    </div>
  );

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-xl agent-prd-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{agent?.emoji || '📨'} {agent?.name || '订单机器人'} · 在线体验</h3>
          <button className="icon-btn" onClick={onClose} aria-label="关闭">✕</button>
        </div>
        <div className="agent-prd-body">
          <div className="prd-intro">
            <div className="prd-intro-sub">
              {agent?.desc || '把客户邮件、网页询盘、聊天记录里的订单原文粘贴进来，自动抽取成结构化工单。'}
            </div>
          </div>

          <div className="prd-form">
            <ShowcasePicker agentId={agent?.id} active={demo?.label} onShow={showDemo} onUse={useDemo} />
            <div className="prd-field">
              <label>订单原文 <span className="prd-req">*</span></label>
              <textarea value={text} maxLength={12000} rows={7}
                        placeholder={'例如粘贴一封客户订单邮件：\n"李经理 138xxxx8888：我司（华阳汽车零部件）需订购 304 不锈钢法兰盘 DN50 带颈对焊 2000 件，12 月 20 日前交货到苏州仓库，木箱包装……"'}
                        onChange={e => setText(e.target.value)}
                        onKeyDown={e => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) extract(); }} />
              <div className="prd-count">{text.length}/12000</div>
            </div>
            <div className="prd-actions">
              <button className="btn btn-primary" onClick={extract} disabled={!text.trim() || loading}>
                {loading ? '正在抽取工单…' : '抽取工单'}
              </button>
              <span className="agent-kb-tip">Ctrl + Enter 快速提交</span>
            </div>
            {fillTip && <div style={{ margin: '8px 0', fontSize: 13, color: '#0369a1' }}>{fillTip}</div>}
            {loading && <div className="prd-loading"><span className="prd-spinner" /> AI 正在解析订单原文，请稍候…</div>}
            {err && <div className="prd-err">{err}</div>}
          </div>

          {(demo || result) && (
            <DemoSlot demo={demo} title={agent?.name || '订单机器人'}
                      onClose={() => setDemo(null)}
                      onUse={() => { useDemo(demo); setDemo(null); }}>
            <div className="prd-result">
              <div className="prd-result-bar">
                <span className={`prd-badge ${missing.length === 0 ? 'ok' : 'muted'}`}>
                  {missing.length === 0 ? '关键字段齐全' : `缺失字段 ${missing.length} 项`}
                </span>
                <span className="prd-badge muted">
                  置信度：{typeof confidence === 'number' ? Math.round(confidence * 100) + '%' : '—'}
                </span>
                <button className="btn btn-sm btn-ghost" disabled={submitting || !!demo}
                        onClick={submitApproval}
                        title={demo ? '示例结果不能提交审批，请用自己的数据跑一遍' : undefined}>
                  {submitting ? '提交中…' : '提交人工审批'}
                </button>
              </div>
              <AgentBoundary text={agent?.boundary} />
              {approvalMsg && <div style={{ margin: '8px 0', fontSize: 13, color: '#15803d' }}>{approvalMsg}</div>}
              {missing.length > 0 && (
                <div className="prd-sources" style={{ color: '#b45309' }}>
                  ⚠️ 以下信息原文未提供，建议回询客户以免漏单：
                  {missing.map((m, i) => <span key={i} className="prd-src">{FIELD_CN[m] || m}</span>)}
                </div>
              )}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 24px', margin: '12px 0' }}>
                {fieldRow('订单号', order.order_no)}
                {fieldRow('客户', order.customer)}
                {fieldRow('联系人/方式', order.contact)}
                {fieldRow('交货日期', order.delivery_date)}
              </div>
              <div className="prd-field">
                <label>产品明细（{products.length} 项）</label>
                {products.length > 0 ? (
                  <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 14 }}>
                    <thead>
                      <tr>
                        {['品名', '规格', '数量', '单位'].map(h => (
                          <th key={h} style={{ textAlign: 'left', borderBottom: '1px solid #ddd', padding: '6px 8px' }}>{h}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {products.map((p, i) => (
                        <tr key={i}>
                          {[p.name, p.spec, p.qty, p.unit].map((v, j) => (
                            <td key={j} style={{ borderBottom: '1px solid #eee', padding: '6px 8px' }}>{v || '—'}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                ) : <div style={{ opacity: 0.5, fontSize: 14 }}>未识别到产品条目</div>}
              </div>
              {order.notes && (
                <div className="prd-field">
                  <label>备注</label>
                  <div style={{ fontSize: 14 }}>{order.notes}</div>
                </div>
              )}
            </div>
            </DemoSlot>
          )}
        </div>
      </div>
    </div>
  );
}
