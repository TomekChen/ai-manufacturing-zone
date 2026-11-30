import React, { useEffect, useState } from 'react';
import { apiGet, apiPost, apiDelete } from './api';
import { Icon, ICONS, toHex, withAlpha } from './ui';
import { scenarioName } from './architectureData';

/* ===== 案例分区（A14a）：分类是数据，不是前端常量 =====
   以前分类写死在 main.jsx 的 SCENARIOS 常量里：改一个词要重新构建发布，
   而后台保存接口连分类字段都不落，界面上根本改不动。现在 GET /api/categories
   是唯一真源，卡片只挂 category（分类 id）——改名零迁移，删分类只解绑、案例不丢。
   卡片渲染全项目只有一份 ProjectCard，各分类共用，不按分类复制 JSX。
   scene 字段关联企业架构图的场景 id：卡片标「对应场景」，点击滚到架构图并高亮详情。 */

// 未挂分类的卡片兜底归这里（不进数据库，纯渲染派生，删任何分类都不会让案例消失）
export const UNCATEGORIZED = { id: '__none__', label: '未分类', emoji: '📁', color: '#94a3b8' };

/* 分组：顺序即接口返回顺序；未识别的分类 id 与空分类都落到末尾「未分类」 */
export function groupByCategory(projects, categories) {
  const groups = categories.map((c) => ({ ...c, items: projects.filter((p) => p.category === c.id) }));
  const known = new Set(categories.map((c) => c.id));
  const rest = projects.filter((p) => !known.has(p.category));
  if (rest.length > 0) groups.push({ ...UNCATEGORIZED, items: rest });
  return groups;
}

function scrollToGroup(cid) {
  const el = document.getElementById('case-group-' + cid);
  if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ===== 一张案例卡（各分类共用这份渲染） ===== */
export function ProjectCard({ a, isAdmin, hasDetail, onEdit, onDelete, onBook, onScene, onDetail }) {
  const pc = toHex(a.color);
  const scene = a.scene ? scenarioName(a.scene) : '';
  return (
    <div className="agent-card" style={{ '--proj-color': pc, '--proj-soft': withAlpha(pc, 0.14), '--proj-glow': withAlpha(pc, 0.35) }}>
      <div className="agent-image-wrap">
        {a.image ? (
          <img src={a.image} alt={a.name} className="agent-image" />
        ) : (
          <div className="agent-image agent-image-fallback" style={{ background: `linear-gradient(135deg, ${withAlpha(pc, 0.55)}, ${pc})` }}>
            <span>{a.emoji || '🤖'}</span>
          </div>
        )}
        {isAdmin && a.id && (
          <div className="agent-card-actions">
            <button className="agent-card-action" onClick={() => onEdit(a)} title="编辑"><Icon d={ICONS.edit} size={14} /></button>
            <button className="agent-card-action danger" onClick={() => onDelete(a.id)} title="删除"><Icon d={ICONS.trash} size={14} /></button>
          </div>
        )}
      </div>
      <div className="agent-header">
        <div className="agent-avatar" style={{ background: `linear-gradient(135deg, ${withAlpha(pc, 0.55)}, ${pc})` }}>
          {a.image ? <img src={a.image} alt={a.name} /> : <span>{a.emoji || '🤖'}</span>}
        </div>
        <div>
          <div className="agent-name">{a.name}</div>
          <div className="agent-role">{a.role}</div>
        </div>
      </div>
      <p className="agent-desc">{a.desc}</p>
      {Array.isArray(a.caps) && a.caps.length > 0 && (
        <ul className="agent-capabilities">
          {a.caps.map((c, j) => <li key={j}>{c}</li>)}
        </ul>
      )}
      {scene && (
        <div className="case-scene">
          对应场景：
          <button type="button" className="case-scene-btn" onClick={() => onScene && onScene(a.scene)} title="跳到企业架构图看该场景的做法">{scene} ↗</button>
        </div>
      )}
      <div className="agent-footer">
        <div className={`agent-status ${a.alive ? 'online' : 'offline'}`}>
          <span className="agent-status-dot"></span>
          {a.alive ? '运行中' : '待演示'}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          {onDetail && hasDetail && (
            /* A15：详情取自交付时写好的案例详情页，服务停着也能点开看懂，不靠能不能访问 */
            <button className="btn btn-sm btn-ghost" onClick={() => onDetail(a)}>查看详情</button>
          )}
          {a.alive ? (
            a.url && <a className="agent-link" href={a.url} target="_blank" rel="noreferrer">访问项目 →</a>
          ) : (
            /* 项目未常驻时，把死链换成预约演示入口（提交后邮件通知管理员） */
            <button className="btn btn-primary btn-sm" onClick={() => onBook(a)}>预约演示</button>
          )}
        </div>
      </div>
    </div>
  );
}

/* ===== 分区展示：顶部 chips 做锚点，下面每个分类一个区块 ===== */
export default function CaseGroups({ projects, categories, detailIds, isAdmin, onEdit, onDelete, onBook, onAdd, onScene, onDetail }) {
  const [active, setActive] = useState('');  // 仅记录跳转过哪一类，不过滤其他分类
  const withDetail = new Set(detailIds || []);
  const all = groupByCategory(projects || [], categories || []);
  // 客户只看得到有案例的分类；管理员空分类照样显示，才知道该往哪儿挂新项目
  const groups = isAdmin ? all : all.filter((g) => g.items.length > 0);

  const jump = (cid) => { setActive(cid); scrollToGroup(cid); };

  return (
    <>
      {groups.length > 1 && (
        <div className="scenario-chips">
          {groups.map((g) => (
            <button key={g.id} className={`scenario-chip${active === g.id ? ' active' : ''}`} onClick={() => jump(g.id)}>
              {g.emoji ? `${g.emoji} ` : ''}{g.label} · {g.items.length}
            </button>
          ))}
        </div>
      )}
      {groups.map((g) => (
        <div className="case-group" key={g.id} id={'case-group-' + g.id}>
          <div className="case-group-head">
            <span className="case-group-dot" style={{ background: toHex(g.color) }}></span>
            <span className="case-group-name">{g.label}</span>
            <span className="case-group-count">{g.items.length} 个案例</span>
            {g.desc && <span className="case-group-desc">{g.desc}</span>}
            {isAdmin && g.id !== UNCATEGORIZED.id && (
              <button type="button" className="btn btn-sm btn-ghost" onClick={() => onAdd(g.id)}>＋ 在此分类新增</button>
            )}
          </div>
          {g.items.length > 0 ? (
            <div className="agents-grid">
              {g.items.map((a, i) => (
                <ProjectCard key={a.id || g.id + '-' + i} a={a} isAdmin={isAdmin}
                             hasDetail={withDetail.has(a.id)} onDetail={onDetail}
                             onEdit={onEdit} onDelete={onDelete} onBook={onBook} onScene={onScene} />
              ))}
            </div>
          ) : (
            <p className="scenario-empty">该分类的案例正在整理中，欢迎预约演示、按需定制。</p>
          )}
        </div>
      ))}
    </>
  );
}

/* ===== 后台：分类维护面板（增 / 改名 / 排序 / 删） =====
   改分类不该重新发版，所以这一页就是它的维护入口。删除只解绑，面板会先说清影响几张卡。 */
function CategoryEditorModal({ cat, onClose, onSave }) {
  const [label, setLabel] = useState(cat?.label || '');
  const [emoji, setEmoji] = useState(cat?.emoji || '📁');
  const [desc, setDesc] = useState(cat?.desc || '');
  const [color, setColor] = useState(toHex(cat?.color));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const submit = async (e) => {
    e.preventDefault();
    if (!label.trim()) { setError('分类名称不能为空'); return; }
    setSaving(true); setError('');
    try {
      await onSave({ id: cat?.id, label: label.trim(), emoji: emoji.trim(), desc: desc.trim(), color, order: cat?.order ?? 100 });
    } catch (err) {
      setError(typeof err === 'string' ? err : (err?.message || '保存失败'));
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{cat ? '编辑分类' : '新增分类'}</h3>
          <button className="icon-btn" onClick={onClose}><Icon d={ICONS.close} size={18} /></button>
        </div>
        <form onSubmit={submit} className="admin-form">
          <label>分类名称</label>
          <input type="text" value={label} onChange={(e) => setLabel(e.target.value)} placeholder="如：研发设计" />
          <label>图标</label>
          <input type="text" value={emoji} onChange={(e) => setEmoji(e.target.value)} placeholder="📁" />
          <label>一句话说明（客户看得到）</label>
          <textarea value={desc} onChange={(e) => setDesc(e.target.value)} rows={2} placeholder="这个分类收什么案例" />
          <label>主题色</label>
          <div className="color-picker-row">
            <input type="color" value={color} onChange={(e) => setColor(e.target.value)} className="color-swatch" />
            <input type="text" value={color} onChange={(e) => setColor(e.target.value)} className="color-text" />
          </div>
          {error && <div className="form-error">{error}</div>}
          <p className="field-hint">分类改名不影响已挂上的案例（卡片记的是内部编号）。删除分类只解除归类，案例会落到「未分类」，不会被删掉。</p>
          <div className="modal-actions">
            <button type="button" className="btn btn-ghost" onClick={onClose} disabled={saving}>取消</button>
            <button type="submit" className="btn btn-primary" disabled={saving}>{saving ? '保存中...' : '保存'}</button>
          </div>
        </form>
      </div>
    </div>
  );
}

export function AdminCategories({ token, onChanged }) {
  const [rows, setRows] = useState([]);
  const [editing, setEditing] = useState(null); // null | {} | cat
  const [err, setErr] = useState('');

  const load = () => apiGet('/categories')
    .then((d) => setRows(Array.isArray(d.categories) ? d.categories : []))
    .catch((e) => setErr(e?.message || '分类读取失败'));

  useEffect(() => { load(); }, []);

  const save = async (cat) => {
    try {
      await apiPost('/admin/categories', cat, token);
      setEditing(null);
      await load();
      onChanged && onChanged();
    } catch (e) {
      alert('保存失败：' + (e?.message || '未知错误'));
    }
  };

  const remove = async (cat) => {
    const n = cat.count || 0;
    if (!confirm(n > 0 ? `「${cat.label}」下还有 ${n} 个案例，删除后它们会归到「未分类」，确定删除吗？` : `确定删除分类「${cat.label}」吗？`)) return;
    try {
      const d = await apiDelete('/admin/categories/' + cat.id, token);
      setRows(d.categories || []);
      onChanged && onChanged();
    } catch (e) {
      alert('删除失败：' + (e?.message || '未知错误'));
    }
  };

  /* 上移/下移：交换位置后按新顺序重写 order，只提交真正变化的那几条 */
  const move = async (idx, dir) => {
    const j = idx + dir;
    if (j < 0 || j >= rows.length) return;
    const next = rows.slice();
    [next[idx], next[j]] = [next[j], next[idx]];
    const steps = next.map((r, i) => ({ ...r, order: (i + 1) * 10 }));
    try {
      for (let i = 0; i < steps.length; i += 1) {
        if (steps[i].order !== rows[i].order) await apiPost('/admin/categories', steps[i], token);
      }
      await load();
      onChanged && onChanged();
    } catch (e) {
      alert('排序失败：' + (e?.message || '未知错误'));
    }
  };

  return (
    <>
      <div className="admin-toolbar">
        <button className="btn btn-primary" onClick={() => setEditing({})}>
          <Icon d={ICONS.plus} size={16} /> 新增分类
        </button>
        <button className="btn btn-ghost" onClick={load}>
          <Icon d={ICONS.heart} size={16} /> 重新读取
        </button>
      </div>
      {err && <div className="form-error">{err}</div>}
      <div className="admin-table-wrap">
        <table className="admin-table">
          <thead>
            <tr><th>顺序</th><th>分类</th><th>说明</th><th>案例数</th><th>操作</th></tr>
          </thead>
          <tbody>
            {rows.map((r, i) => (
              <tr key={r.id}>
                <td>
                  <button className="icon-btn" onClick={() => move(i, -1)} disabled={i === 0} title="上移">↑</button>
                  <button className="icon-btn" onClick={() => move(i, 1)} disabled={i === rows.length - 1} title="下移">↓</button>
                </td>
                <td><strong>{r.emoji} {r.label}</strong><div className="muted">内部编号 {r.id}</div></td>
                <td className="muted">{r.desc || '—'}</td>
                <td>{r.count}</td>
                <td>
                  <button className="icon-btn" onClick={() => setEditing(r)} title="编辑"><Icon d={ICONS.edit} size={16} /></button>
                  <button className="icon-btn" onClick={() => remove(r)} title="删除"><Icon d={ICONS.trash} size={16} /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="field-hint">分类只影响案例区的分组顺序与标题；卡片挂的是内部编号，所以改名、调序都不用重发版，也不会把案例弄丢。</p>
      {editing && <CategoryEditorModal cat={editing.id ? editing : null} onClose={() => setEditing(null)} onSave={save} />}
    </>
  );
}
