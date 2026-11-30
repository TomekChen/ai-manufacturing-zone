import React, { useEffect, useState } from 'react';
import { Icon, ICONS } from './ui';

/* ===== 案例详情弹窗（A15）：项目不常驻，也要让客户点得开、看得懂 =====
   案例卡只有四行能力标签，服务一停，点进去是白屏，客户就只能理解成「编的」。这里把当初
   交付时写好的详情页（核心功能 / 操作说明 / 应用场景）搬进来，内容取自后台案例详情接口，
   前端不写死任何一条文案——文案改了不用重新发版。

   数据来自 /api/cases/<id>/detail（种子 + 后台覆盖，见 case_detail.py）。图片是部署时
   随包落地的本地文件（/uploads/case/...），不热链任何外部地址，所以断网、换机都不挂图。
   样式全部复用 .modal-backdrop / .modal / .agent-prd-body / .prd-badge / .modal-actions，
   与示例浮层同一套壳，不新增 CSS。 */

const IMG = { width: '100%', borderRadius: 10, display: 'block' };

function Section({ title, hint, children }) {
  return (
    <div style={{ marginTop: 22 }}>
      <div className="prd-result-bar" style={{ marginBottom: 6 }}>
        <span className="prd-badge ok">{title}</span>
        {hint && <span className="muted" style={{ fontSize: 13 }}>{hint}</span>}
      </div>
      {children}
    </div>
  );
}

/* 一张功能/场景卡：标题 + 说明 +（功能）要点 或（场景）客户价值，配图放在文字右侧 */
function Block({ item, valueLabel }) {
  return (
    <div style={{ display: 'flex', gap: 12, padding: '10px 0', borderTop: '1px solid rgba(15,23,42,.06)' }}>
      <div style={{ flex: '1 1 320px', minWidth: 0 }}>
        <div style={{ fontSize: 14.5, fontWeight: 600 }}>{item.title}</div>
        {item.description && <p className="agent-desc" style={{ margin: '4px 0 6px' }}>{item.description}</p>}
        {Array.isArray(item.highlights) && item.highlights.length > 0 && (
          <div className="prd-result-bar" style={{ margin: 0 }}>
            {item.highlights.map(h => <span key={h} className="prd-badge muted">{h}</span>)}
          </div>
        )}
        {item.coreValue && (
          <div style={{ fontSize: 13, color: '#0369a1', marginTop: 4 }}>{valueLabel}：{item.coreValue}</div>
        )}
      </div>
      {item.image && (
        <img src={item.image} alt={item.title} loading="lazy"
             style={{ width: 210, flex: 'none', objectFit: 'cover', borderRadius: 10 }} />
      )}
    </div>
  );
}

/* 操作说明按纯文本逐行渲染，但平台稿里可能夹着 markdown 内联图 ![](/uploads/…)。
   语法原样显示等于给客户看源码，这里把文字段和图按原顺序拆开，图渲染成真图。 */
function RichText({ text }) {
  const parts = text.split(/!\[[^\]]*\]\((\/[^)\s]+)\)/);
  return (
    <>
      {parts.map((p, i) => i % 2
        ? <img key={i} src={p} alt="" loading="lazy" style={{ ...IMG, margin: '2px 0 12px' }} />
        : p.trim() && <div key={i} className="agent-desc"
                           style={{ whiteSpace: 'pre-line', lineHeight: 1.85 }}>{p}</div>)}
    </>
  );
}

export default function CaseDetailModal({ project, onClose, onBook }) {
  const [detail, setDetail] = useState(null);
  const [err, setErr] = useState('');

  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  useEffect(() => {
    let alive = true;
    fetch('/api/cases/' + encodeURIComponent(project.id) + '/detail')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status === 404 ? '该案例详情正在整理中' : '详情加载失败'))))
      .then((d) => { if (alive) setDetail(d.detail); })
      .catch((e) => { if (alive) setErr(e.message || '详情加载失败'); });
    return () => { alive = false; };
  }, [project.id]);

  const features = detail?.coreFeatures || [];
  const scenes = detail?.applicationScenarios || [];
  const gallery = detail?.descriptionImages || [];

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-xl agent-prd-modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{project.emoji || '🏭'} {project.name} · 案例详情</h3>
          <button className="icon-btn" onClick={onClose} aria-label="关闭"><Icon d={ICONS.close} size={18} /></button>
        </div>
        <div className="agent-prd-body">
          {err && <div className="prd-err">{err}</div>}
          {!err && !detail && <div className="prd-loading"><span className="prd-spinner" /> 正在加载案例详情…</div>}
          {detail && (
            <>
              {detail.coverImage && (
                <img src={detail.coverImage} alt={project.name} style={{ ...IMG, marginTop: 4 }} />
              )}
              <p className="agent-desc" style={{ marginTop: 12 }}>{project.desc}</p>
              {Array.isArray(project.caps) && project.caps.length > 0 && (
                <div className="prd-result-bar" style={{ marginTop: 8 }}>
                  {project.caps.map(c => <span key={c} className="prd-badge muted">{c}</span>)}
                </div>
              )}
              {gallery.length > 0 && (
                <div style={{ display: 'grid', gridTemplateColumns: `repeat(auto-fit,minmax(220px,1fr))`, gap: 10, marginTop: 12 }}>
                  {gallery.map((src, i) => <img key={src} src={src} alt={`${project.name} 界面 ${i + 1}`} loading="lazy" style={IMG} />)}
                </div>
              )}

              {features.length > 0 && (
                <Section title="核心功能">
                  {features.map((f, i) => <Block key={f.title || i} item={f} />)}
                </Section>
              )}

              {(detail.operationInstructions || '').trim() && (
                <Section title="操作说明"
                         hint={project.alive ? '按这个顺序点，就能把主流程走一遍'
                                             : '以下为交付时的操作路径；该服务当前未常驻，演示时由我们现场打开'}>
                  <RichText text={detail.operationInstructions.trim()} />
                </Section>
              )}

              {scenes.length > 0 && (
                <Section title="应用场景">
                  {scenes.map((s, i) => <Block key={s.title || i} item={s} valueLabel="客户价值" />)}
                </Section>
              )}
            </>
          )}
          <div className="modal-actions">
            {project.alive && project.url && (
              <a className="btn btn-primary" href={project.url} target="_blank" rel="noreferrer">访问项目 →</a>
            )}
            {!project.alive && onBook && (
              <button className="btn btn-primary" onClick={() => onBook(project)}>预约演示</button>
            )}
            <button className="btn btn-ghost" onClick={onClose}>关闭</button>
          </div>
        </div>
      </div>
    </div>
  );
}
