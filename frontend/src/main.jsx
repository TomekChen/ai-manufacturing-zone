import React, { useState, useEffect, useCallback } from 'react';
import ReactDOM from 'react-dom/client';
import './style.css';
import ArchitectureDiagram from './ArchitectureDiagram';
import KnowledgeQA from './KnowledgeQA';
import LinkFooter from './LinkFooter';
import AdminKB from './AdminKB';
import AdminLinks from './AdminLinks';
import AdminAnalytics from './AdminAnalytics';
import AdminEval from './AdminEval';
import AdminPRD from './AdminPRD';
import AgentPRD from './AgentPRD';
import AgentKB from './AgentKB';
import AgentOrder from './AgentOrder';
import AgentRecon from './AgentRecon';
import AgentScenes from './AgentScenes';
import DemoBooking from './DemoBooking';
import AdminBookings from './AdminBookings';
import AdminSessions from './AdminSessions';
import AdminOrderMail from './AdminOrderMail';
import AdminApproval from './AdminApproval';
import AdminWebCapture from './AdminWebCapture';
import AdminListing from './AdminListing';
import { Icon, ICONS, toHex, withAlpha } from './ui';
import CaseGroups, { AdminCategories } from './Cases';
import CaseDetailModal from './CaseDetailModal';
import { SCENARIO_OPTIONS } from './architectureData';

import { API_BASE, readError, apiGet, apiPost, apiDelete, apiUpload } from './api';

/* 主题：在 React 挂载前先把 data-theme 写到 <html>，避免首帧闪一下 */
try {
  const saved = localStorage.getItem('mz_theme');
  document.documentElement.setAttribute('data-theme', saved === 'dark' ? 'dark' : 'light');
} catch {
  document.documentElement.setAttribute('data-theme', 'light');
}

const AGENTS_FALLBACK = [
  {
    emoji: '🔧', color: 'blue', name: '设备医生', category: 'asset', role: '预测性维护智能体',
    desc: '7×24 小时监测设备健康状态，通过振动频谱分析和温度趋势预测，提前发现潜在故障。',
    caps: ['振动频谱实时分析', '故障预警提前 7-30 天', '自动生成维护工单', '备件库存智能建议'],
  },
  {
    emoji: '🔍', color: 'green', name: '质量鹰眼', category: 'qc', role: 'AI 质检智能体',
    desc: '基于深度学习的视觉检测系统，支持多种缺陷类型的实时识别与分类。',
    caps: ['检测精度 ≥ 99.5%', '支持 20+ 缺陷类型', '毫秒级响应速度', '缺陷趋势统计分析'],
  },
  {
    emoji: '📋', color: 'purple', name: '排产大师', category: 'prod', role: '智能排程智能体',
    desc: '多约束优化排产引擎，在交期、产能、物料、成本之间找到最优平衡点。',
    caps: ['排产效率提升 10 倍', '支持 50+ 约束条件', '动态插单快速响应', '产能利用率提升 15%'],
  },
  {
    emoji: '🛡️', color: 'orange', name: '安全卫士', category: 'prod', role: '安全监控智能体',
    desc: '融合视频 AI 与 IoT 传感器数据，实时监测人员行为、环境参数和设备状态。',
    caps: ['违规行为实时告警', '环境参数越线预警', '应急预案自动触发', '安全报表自动生成'],
  },
  {
    emoji: '📊', color: 'cyan', name: '数据炼金师', category: 'data', role: '数据分析智能体',
    desc: '打通 ERP、MES、SCADA 等系统数据壁垒，提供全局数据视图和智能洞察。',
    caps: ['多源数据自动融合', '自然语言查询分析', '异常模式自动发现', '管理驾驶舱实时看板'],
  },
  {
    emoji: '⚡', color: 'pink', name: '能效管家', category: 'prod', role: '能源优化智能体',
    desc: '实时追踪能耗数据，识别浪费模式，自动调节设备运行参数实现节能降耗。',
    caps: ['能耗降低 20-35%', '峰谷用电智能调度', '碳排放实时核算', '节能方案自动推荐'],
  },
];

/* ===== 数据请求封装：统一在 src/api.js（R1 去重） ===== */

/* ===== 管理员登录弹窗 ===== */
function AdminLoginModal({ onClose, onLogin }) {
  const [account, setAccount] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true); setError('');
    try {
      const data = await apiPost('/admin/login', { account, password });
      if (data.token) {
        localStorage.setItem('admin_token', data.token);
        onLogin(data.token);
        onClose();
      }
    } catch (err) {
      setError('账号或密码错误');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>管理员入口</h3>
          <button className="icon-btn" onClick={onClose}><Icon d={ICONS.close} size={18} /></button>
        </div>
        <form onSubmit={handleSubmit} className="admin-form">
          <label>账号</label>
          <input type="text" value={account} onChange={(e) => setAccount(e.target.value)} placeholder="请输入管理员账号" required />
          <label>密码</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="请输入管理员密码" required />
          {error && <div className="form-error">{error}</div>}
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? '登录中...' : '登录'}
          </button>
        </form>
      </div>
    </div>
  );
}

/* ===== 探测结果徽标 ===== */
function ProbeBadge({ res }) {
  const ok = res.alive;
  const detail = ok
    ? (res.status ? `在线 · HTTP ${res.status}` : '在线 · 可达')
    : (res.error || '不可达');
  return (
    <span className={`probe-badge ${ok ? 'ok' : 'fail'}`} title={res.url || ''}>
      <span className="probe-dot"></span>{detail}
    </span>
  );
}

/* ===== 项目管理弹窗 =====
   分类与场景（A14a）都来自接口：卡片存的是分类 id 和架构图场景 id，
   这里改的是归类，不把中文名写进卡片，改名也就不需要迁移数据。 */
function ProjectEditorModal({ project, categories, token, onClose, onSave }) {
  const [name, setName] = useState(project?.name || '');
  const [category, setCategory] = useState(project?.category || '');
  const [scene, setScene] = useState(project?.scene || '');
  const [role, setRole] = useState(project?.role || '');
  const [desc, setDesc] = useState(project?.desc || '');
  const [url, setUrl] = useState(project?.url || '');
  const [heartbeatUrl, setHeartbeatUrl] = useState(project?.heartbeatUrl || '');
  const [image, setImage] = useState(project?.image || '');
  const [preview, setPreview] = useState(project?.image || '');
  const [caps, setCaps] = useState(project?.caps?.join('\n') || '');
  const [color, setColor] = useState(project?.color || 'blue');
  const [emoji, setEmoji] = useState(project?.emoji || '');
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [formError, setFormError] = useState('');
  const [probing, setProbing] = useState(false);
  const [probeResult, setProbeResult] = useState(null); // {target, alive, status, error}

  const handleProbe = async (target) => {
    const u = (target === 'heartbeat' ? (heartbeatUrl || url) : url).trim();
    if (!u) { setProbeResult({ target, alive: false, error: '请先填写地址' }); return; }
    setProbing(true); setProbeResult(null);
    try {
      const res = await apiPost('/admin/probe', { url: u }, token);
      setProbeResult({ target, url: u, ...res });
    } catch (err) {
      setProbeResult({ target, url: u, alive: false, error: err?.message || '探测失败' });
    } finally {
      setProbing(false);
    }
  };

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    if (!file.type.startsWith('image/')) {
      alert('请选择图片文件');
      return;
    }
    setPreview(URL.createObjectURL(file));
    setUploading(true);
    try {
      const data = await apiUpload(file, token);
      setImage(data.url);
    } catch (err) {
      alert('图片上传失败：' + err.message);
    } finally {
      setUploading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (uploading) {
      setFormError('图片正在上传中，请稍后再保存');
      return;
    }
    setSaving(true);
    setFormError('');
    try {
      await onSave({
        id: project?.id,
        name,
        category,
        scene,
        emoji,
        role,
        desc,
        url,
        heartbeatUrl,
        image,
        caps: caps.split('\n').map(s => s.trim()).filter(Boolean),
        color,
      });
    } catch (err) {
      setFormError(typeof err === 'string' ? err : (err?.message || '保存失败'));
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-lg" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{project?.id ? '编辑项目' : '新增项目'}</h3>
          <button className="icon-btn" onClick={onClose}><Icon d={ICONS.close} size={18} /></button>
        </div>
        <form onSubmit={handleSubmit} className="admin-form">
          <label>项目名称</label>
          <input type="text" value={name} onChange={(e) => setName(e.target.value)} placeholder="如：设备医生" required />
          <div className="form-grid-3">
            <div>
              <label>图标</label>
              <input type="text" value={emoji} onChange={(e) => setEmoji(e.target.value)} placeholder="🏭" maxLength={4} />
            </div>
            <div>
              <label>所属分类</label>
              <select value={category} onChange={(e) => setCategory(e.target.value)}>
                <option value="">未分类（不在案例区单独成组）</option>
                {(categories || []).map((c) => <option key={c.id} value={c.id}>{c.emoji} {c.label}</option>)}
              </select>
            </div>
            <div>
              <label>对应企业架构图场景</label>
              <select value={scene} onChange={(e) => setScene(e.target.value)}>
                <option value="">不关联</option>
                {SCENARIO_OPTIONS.map((s) => <option key={s.id} value={s.id}>{s.dept} · {s.name}</option>)}
              </select>
            </div>
          </div>
          <p className="field-hint">分类和场景都只存编号：后台改分类名、架构图改场景名，这张卡不用重新保存也不会失效。图标只在没上传封面图时显示。</p>
          <label>角色/副标题</label>
          <input type="text" value={role} onChange={(e) => setRole(e.target.value)} placeholder="如：预测性维护智能体" required />
          <label>项目介绍</label>
          <textarea value={desc} onChange={(e) => setDesc(e.target.value)} rows={3} placeholder="请输入项目简介" required />
          <label>访问地址（用户点击跳转的地址）</label>
          <input type="url" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="如 http://47.115.223.159:8812/" required />
          <div className="field-actions">
            <button type="button" className="btn btn-ghost btn-sm" onClick={() => handleProbe('url')} disabled={probing}>
              <Icon d={ICONS.heart} size={14} /> {probing ? '测试中...' : '测试访问地址连通'}
            </button>
            {probeResult && probeResult.target === 'url' && <ProbeBadge res={probeResult} />}
          </div>
          <label>心跳检测地址（服务器内部探测用）</label>
          <input type="url" value={heartbeatUrl} onChange={(e) => setHeartbeatUrl(e.target.value)} placeholder="本服务器上的项目请填内网地址，如 http://127.0.0.1:8804/；留空则用访问地址探测" />
          <p className="field-hint">
            心跳由服务器本机发起。若项目就部署在本服务器，用外网地址（如 180.127.11.169:21xxx）会因无法回环而误报"离线"，请填该服务的内网地址 <code>http://127.0.0.1:内部端口/</code>。
          </p>
          <div className="field-actions">
            <button type="button" className="btn btn-ghost btn-sm" onClick={() => handleProbe('heartbeat')} disabled={probing}>
              <Icon d={ICONS.heart} size={14} /> {probing ? '测试中...' : '测试心跳地址连通'}
            </button>
            {probeResult && probeResult.target === 'heartbeat' && <ProbeBadge res={probeResult} />}
          </div>
          <label>项目图片</label>
          <div className="image-upload">
            <input id="project-image" type="file" accept="image/*" onChange={handleFileChange} />
            <label htmlFor="project-image" className="image-upload-area">
              {preview ? (
                <img src={preview} alt="预览" className="image-preview" />
              ) : (
                <div className="image-upload-placeholder">
                  <Icon d={ICONS.plus} size={28} />
                  <span>点击或拖拽上传图片</span>
                  <small>支持 JPG、PNG、GIF、WebP，最大 5MB</small>
                </div>
              )}
            </label>
            {uploading && <div className="image-upload-hint">上传中...</div>}
            {image && !uploading && <div className="image-upload-hint">已上传，保存后生效</div>}
          </div>
          <label>能力要点（每行一条）</label>
          <textarea value={caps} onChange={(e) => setCaps(e.target.value)} rows={3} placeholder="每行一条能力" />
          <label>主题色（用于卡片顶部色条、头像、访问按钮配色）</label>
          <div className="color-picker-row">
            <input type="color" value={toHex(color)} onChange={(e) => setColor(e.target.value)} className="color-swatch" />
            <input type="text" value={color} onChange={(e) => setColor(e.target.value)} placeholder="#3b82f6 或命名色" className="color-text" />
            <span className="color-preview-name">{toHex(color)}</span>
          </div>
          {formError && <div className="form-error">{formError}</div>}
          <div className="modal-actions">
            <button type="button" className="btn btn-ghost" onClick={onClose} disabled={saving}>取消</button>
            <button type="submit" className="btn btn-primary" disabled={uploading || saving}>{uploading ? '上传中...' : (saving ? '保存中...' : '保存')}</button>
          </div>
        </form>
      </div>
    </div>
  );
}

/* ===== 管理员面板 ===== */
function AdminPanel({ config, projects, categories, token, onClose, onChange, onAddProject, onEditProject }) {
  const categoryName = (id) => (categories || []).find((c) => c.id === id)?.label || '未分类';
  const [activeTab, setActiveTab] = useState('projects');
  const [localConfig, setLocalConfig] = useState(config || {});

  useEffect(() => { setLocalConfig(config || {}); }, [config]);

  const deleteProject = async (id) => {
    if (!confirm('确定删除该项目吗？')) return;
    try {
      await apiDelete(`/admin/projects/${id}`, token);
      onChange();
    } catch (err) {
      alert('删除失败：' + err.message);
    }
  };

  const saveConfig = async () => {
    const hexRe = /^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/;
    const title = (localConfig.title || '').trim();
    if (!title) { alert('站点标题不能为空'); return; }
    if (localConfig.accent && !hexRe.test(localConfig.accent.trim())) {
      alert('主色调格式不正确，请使用 #rgb 或 #rrggbb，例如 #3b82f6'); return;
    }
    if (localConfig.canvas && !hexRe.test(localConfig.canvas.trim())) {
      alert('背景色格式不正确，请使用 #rgb 或 #rrggbb，例如 #0b0b0f'); return;
    }
    try {
      await apiPost('/admin/config', { ...localConfig, title }, token);
      onChange();
      alert('配置已保存');
    } catch (err) {
      alert('保存失败：' + err.message);
    }
  };

  const resetConfig = async () => {
    if (!confirm('确定恢复默认外观配置吗？当前的站点标题、主色调、背景色都会被重置。')) return;
    try {
      const def = await apiPost('/admin/config/reset', {}, token);
      setLocalConfig(def || {});
      onChange();
      alert('已恢复默认外观配置');
    } catch (err) {
      alert('恢复失败：' + err.message);
    }
  };

  const triggerHeartbeat = async () => {
    try {
      await apiPost('/admin/heartbeat', {}, token);
      onChange();
      alert('心跳检测已触发');
    } catch (err) {
      alert('触发失败：' + err.message);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-xl" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>管理员控制台</h3>
          <button className="icon-btn" onClick={onClose}><Icon d={ICONS.close} size={18} /></button>
        </div>
        <div className="admin-tabs">
          <button className={activeTab === 'projects' ? 'active' : ''} onClick={() => setActiveTab('projects')}>项目管理</button>
          <button className={activeTab === 'categories' ? 'active' : ''} onClick={() => setActiveTab('categories')}>案例分类</button>
          <button className={activeTab === 'kb' ? 'active' : ''} onClick={() => setActiveTab('kb')}>知识库管理</button>
          <button className={activeTab === 'analytics' ? 'active' : ''} onClick={() => setActiveTab('analytics')}>问答分析</button>
          <button className={activeTab === 'eval' ? 'active' : ''} onClick={() => setActiveTab('eval')}>评测</button>
          <button className={activeTab === 'prd' ? 'active' : ''} onClick={() => setActiveTab('prd')}>PRD 生成</button>
          <button className={activeTab === 'links' ? 'active' : ''} onClick={() => setActiveTab('links')}>友情链接</button>
          <button className={activeTab === 'bookings' ? 'active' : ''} onClick={() => setActiveTab('bookings')}>预约演示</button>
          <button className={activeTab === 'sessions' ? 'active' : ''} onClick={() => setActiveTab('sessions')}>方案会话</button>
          <button className={activeTab === 'ordermail' ? 'active' : ''} onClick={() => setActiveTab('ordermail')}>订单捕获</button>
          <button className={activeTab === 'approval' ? 'active' : ''} onClick={() => setActiveTab('approval')}>审批留痕</button>
          <button className={activeTab === 'webcapture' ? 'active' : ''} onClick={() => setActiveTab('webcapture')}>网页抓单</button>
          <button className={activeTab === 'listing' ? 'active' : ''} onClick={() => setActiveTab('listing')}>上架物料</button>
          <button className={activeTab === 'config' ? 'active' : ''} onClick={() => setActiveTab('config')}>外观配置</button>
        </div>
        <div className="admin-body">
          {activeTab === 'projects' && (
            <>
              <div className="admin-toolbar">
                <button className="btn btn-primary" onClick={onAddProject}>
                  <Icon d={ICONS.plus} size={16} /> 新增项目
                </button>
                <button className="btn btn-ghost" onClick={triggerHeartbeat}>
                  <Icon d={ICONS.heart} size={16} /> 立即心跳检测
                </button>
              </div>
              <div className="admin-table-wrap">
                <table className="admin-table">
                  <thead>
                    <tr><th>名称</th><th>分类</th><th>地址</th><th>状态</th><th>操作</th></tr>
                  </thead>
                  <tbody>
                    {(projects || []).map(p => (
                      <tr key={p.id}>
                        <td><strong>{p.name}</strong><div className="muted">{p.role}</div></td>
                        <td className="muted">{categoryName(p.category)}</td>
                        <td className="muted" style={{maxWidth:260,overflow:'hidden',textOverflow:'ellipsis',whiteSpace:'nowrap'}}>{p.url}</td>
                        <td>
                          <span className={`status-pill ${p.alive ? 'online' : 'offline'}`}>
                            {p.alive ? '运行中' : '离线'}
                          </span>
                        </td>
                        <td>
                          <button className="icon-btn" onClick={() => onEditProject(p)} title="编辑"><Icon d={ICONS.edit} size={16} /></button>
                          <button className="icon-btn" onClick={() => deleteProject(p.id)} title="删除"><Icon d={ICONS.trash} size={16} /></button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          )}
          {activeTab === 'categories' && <AdminCategories token={token} onChanged={onChange} />}
          {activeTab === 'kb' && <AdminKB token={token} />}
          {activeTab === 'analytics' && <AdminAnalytics token={token} />}
          {activeTab === 'eval' && <AdminEval token={token} />}
          {activeTab === 'prd' && <AdminPRD token={token} />}
          {activeTab === 'links' && <AdminLinks token={token} />}
          {activeTab === 'bookings' && <AdminBookings token={token} />}
          {activeTab === 'sessions' && <AdminSessions token={token} />}
          {activeTab === 'ordermail' && <AdminOrderMail token={token} />}
          {activeTab === 'approval' && <AdminApproval token={token} />}
          {activeTab === 'webcapture' && <AdminWebCapture token={token} />}
          {activeTab === 'listing' && <AdminListing token={token} />}
          {activeTab === 'config' && (
            <div className="admin-form">
              <label>站点标题</label>
              <input type="text" value={localConfig.title || ''} onChange={(e) => setLocalConfig({...localConfig, title: e.target.value})} />
              <label>主色调</label>
              <div className="color-picker-row">
                <input type="color" value={toHex(localConfig.accent)} onChange={(e) => setLocalConfig({...localConfig, accent: e.target.value})} className="color-swatch" />
                <input type="text" value={localConfig.accent || ''} onChange={(e) => setLocalConfig({...localConfig, accent: e.target.value})} placeholder="#3b82f6" className="color-text" />
              </div>
              <label>画布背景色</label>
              <div className="color-picker-row">
                <input type="color" value={toHex(localConfig.canvas)} onChange={(e) => setLocalConfig({...localConfig, canvas: e.target.value})} className="color-swatch" />
                <input type="text" value={localConfig.canvas || ''} onChange={(e) => setLocalConfig({...localConfig, canvas: e.target.value})} placeholder="#0b0b0f" className="color-text" />
              </div>
              <div className="modal-actions">
                <button className="btn btn-ghost" onClick={resetConfig}>恢复默认</button>
                <button className="btn btn-primary" onClick={saveConfig}>保存外观配置</button>
              </div>
              <p className="field-hint">改坏了外观？点「恢复默认」一键还原内置的站点标题、主色调（#3b82f6）与背景色（#0b0b0f）。</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

/* ===== 主应用 ===== */
/* ===== P1 首页包装升级：套件闭环 / 部门场景 / 演示动线（配置即改，无需动逻辑） ===== */
// 智能体四步闭环（按注册表 id 映射；新智能体可不配，卡片自动省略该行）
const AGENT_FLOWS = {
  'prd-advisor': ['聊需求', '出草案', '对标知识库', '迭代成稿'],
  'kb-assistant': ['提问题', '检索知识库', '附引用作答', '不足即明说'],
};

// 演示动线：一条照着点就能讲的 3 分钟剧本（kind=agent 打开体验弹窗，kind=link 新窗口打开外部系统）
const TOUR_STEPS = [
  { no: '01', title: '客户来了，先出方案', desc: '跟售前方案师聊几句需求，当场生成一份对标知识库的《AI 落地方案》草案。', cta: '打开售前方案师', kind: 'agent', agentId: 'prd-advisor' },
  { no: '02', title: '方案说法，要有依据', desc: '把方案里的问题抛给知识管家，回答附知识库引用出处，引用不足时明确说明、不编造。', cta: '打开知识管家', kind: 'agent', agentId: 'kb-assistant' },
  { no: '03', title: 'AI 质检，长什么样', desc: '打开已上线的工业缺陷检测系统，看方案里的能力真实跑在产线数据上。', cta: '打开缺陷检测', kind: 'link', url: 'http://47.115.223.159:8090' },
];

function App() {
  const [isAdmin, setIsAdmin] = useState(false);
  const [showLogin, setShowLogin] = useState(false);
  const [showAdmin, setShowAdmin] = useState(false);
  const [token, setToken] = useState(localStorage.getItem('admin_token') || '');
  const [config, setConfig] = useState(null);
  const [projects, setProjects] = useState([]);
  const [categories, setCategories] = useState([]); // 案例分类（A14a：后台可增删改，不再写死前端）
  const [focusScene, setFocusScene] = useState(null); // 案例卡点「对应场景」时传给架构图 { id, tick }
  const [loaded, setLoaded] = useState(false);
  const [editorProject, setEditorProject] = useState(null); // null | {} | project
  const [liveAgents, setLiveAgents] = useState([]); // 已上线智能体注册表（/api/agents）
  const [activeAgent, setActiveAgent] = useState(null); // 正在体验的智能体
  const [bookingFor, setBookingFor] = useState(null); // 预约演示：null | 项目对象
  const [detailIds, setDetailIds] = useState([]); // 有图文详情的案例 id（A15）
  const [caseDetailFor, setCaseDetailFor] = useState(null); // 案例详情弹窗：null | 项目对象
  const [theme, setTheme] = useState(() => {
    if (typeof document !== 'undefined') {
      const t = document.documentElement.getAttribute('data-theme');
      if (t === 'dark' || t === 'light') return t;
    }
    try { return localStorage.getItem('mz_theme') === 'dark' ? 'dark' : 'light'; } catch { return 'light'; }
  });

  const fetchData = useCallback(async () => {
    try {
      const [cfg, projs, cats, caseDetails] = await Promise.all([
        apiGet('/config'),
        apiGet('/projects'),
        // 分类拉不到就退化成不分组的平铺，不影响案例展示
        apiGet('/categories').catch(() => ({ categories: [] })),
        // 详情索引拉不到就不显示「查看详情」，卡片其余部分照常
        apiGet('/case-details').catch(() => ({ ids: [] })),
      ]);
      setConfig(cfg);
      setProjects(projs);
      setCategories(Array.isArray(cats?.categories) ? cats.categories : []);
      setDetailIds(Array.isArray(caseDetails?.ids) ? caseDetails.ids : []);
    } catch (err) {
      console.error(err);
      setConfig({});
      setProjects([]);
    } finally {
      setLoaded(true);
    }
  }, []);

  useEffect(() => {
    fetchData();
    const iv = setInterval(fetchData, 30000);
    return () => clearInterval(iv);
  }, [fetchData]);

  // 智能体注册表只需拉一次；失败静默降级为不显示在线入口（不影响卡片展示）
  useEffect(() => {
    apiGet('/agents')
      .then(d => setLiveAgents(Array.isArray(d) ? d.filter(a => a.status === 'live') : []))
      .catch(() => setLiveAgents([]));
  }, []);

  useEffect(() => {
    if (token) {
      // 简单验证 token 是否有效
      fetch(`${API_BASE}/admin/projects`, { headers: { Authorization: `Bearer ${token}` } })
        .then(r => { if (r.ok) setIsAdmin(true); else localStorage.removeItem('admin_token'); })
        .catch(() => {});
    }
  }, [token]);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    try { localStorage.setItem('mz_theme', theme); } catch {}
  }, [theme]);

  const toggleTheme = () => setTheme(t => (t === 'dark' ? 'light' : 'dark'));

  useEffect(() => {
    if (config?.accent) {
      document.documentElement.style.setProperty('--accent', config.accent);
      document.documentElement.style.setProperty('--accent-deep', adjustColor(config.accent, -20));
      document.documentElement.style.setProperty('--accent-soft', config.accent + '1f');
      document.documentElement.style.setProperty('--accent-glow', config.accent + '40');
    }
    // 背景色只在暗色模式下让管理员自定义覆盖，浅色模式沿用 CSS 默认白底
    if (theme === 'dark' && config?.canvas) {
      document.documentElement.style.setProperty('--canvas', config.canvas);
    } else {
      document.documentElement.style.removeProperty('--canvas');
    }
  }, [config, theme]);

  const handleLogout = () => {
    localStorage.removeItem('admin_token');
    setToken(''); setIsAdmin(false); setShowAdmin(false);
  };

  const saveProject = async (proj) => {
    await apiPost('/admin/projects', proj, token);
    setEditorProject(null);
    fetchData();
  };

  const deleteProject = async (id) => {
    if (!confirm('确定删除该项目吗？')) return;
    try {
      await apiDelete(`/admin/projects/${id}`, token);
      fetchData();
    } catch (err) {
      alert('删除失败：' + (err?.message || '未知错误'));
    }
  };

  // 案例卡的「对应场景」只把场景 id 交给架构图，打开详情与滚动定位都由图自己做
  const focusScenario = (id) => setFocusScene({ id, tick: Date.now() });

  const displayTitle = config?.title || '智能制造专区';
  const displayAgents = projects?.length > 0 ? projects : AGENTS_FALLBACK;
  if (!loaded) return <div className="loading">加载中...</div>;

  return (
    <div className="page">
      <nav className="navbar">
        <div className="container">
          <div className="nav-logo">
            <div className="nav-logo-icon">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 16V8a2 2 0 00-1-1.73l-7-4a2 2 0 00-2 0l-7 4A2 2 0 002 8v8a2 2 0 001 1.73l7 4a2 2 0 002 0l7-4A2 2 0 0021 16z" />
                <path d="M7.5 4.21l4.5 2.6 4.5-2.6M7.5 19.79V14.6L3 12M21 12l-4.5 2.6v5.19M3.27 6.96L12 12.01l8.73-5.05M12 22.08V12" />
              </svg>
            </div>
            {displayTitle}
          </div>
          <ul className="nav-links">
            <li><a href="#agents">智能体</a></li>
            <li><a href="#tour">演示动线</a></li>
            <li><a href="#scenarios">行业场景</a></li>
            <li><a href="#qa">知识问答</a></li>
          </ul>
          <div className="nav-actions">
            <button
              className="btn btn-ghost btn-sm theme-toggle"
              onClick={toggleTheme}
              title={theme === 'dark' ? '切换到白天模式' : '切换到夜间模式'}
              aria-label={theme === 'dark' ? '切换到白天模式' : '切换到夜间模式'}
            >
              <Icon d={theme === 'dark' ? ICONS.sun : ICONS.moon} size={16} />
            </button>
            {isAdmin ? (
              <>
                <button className="btn btn-ghost btn-sm" onClick={() => setShowAdmin(true)}><Icon d={ICONS.settings} size={14} /> 管理</button>
                <button className="btn btn-ghost btn-sm" onClick={handleLogout}><Icon d={ICONS.logout} size={14} /> 退出</button>
              </>
            ) : (
              <button className="btn btn-ghost btn-sm" onClick={() => setShowLogin(true)}><Icon d={ICONS.login} size={14} /> 管理员</button>
            )}
          </div>
        </div>
      </nav>

      {/* P1 包装升级：Hero 首屏 —— 主口号 + 副口号（老板定位原话）+ 双按钮 + 工程化数据背书 */}
      <header className="hero">
        <div className="container">
          <div className="hero-tag">智能制造 · AI 转型解决方案</div>
          <h1 className="hero-title">让每家制造厂，<br />都有自己的 <span className="hero-accent">AI 供应商</span></h1>
          <p className="hero-sub">面向电子、半导体、新能源与精密器械等高新制造企业，按研发、生产、质量、供应、经营五个环节交付 AI 智能体：售前方案、知识问答、订单录入、财务对账、场景分镜已上线，一个门户统一体验、统一预约、统一交付。</p>
          <div className="hero-actions">
            <button className="btn btn-primary" onClick={() => document.getElementById('agents')?.scrollIntoView({ behavior: 'smooth' })}>体验智能体</button>
            <button className="btn btn-ghost" onClick={() => document.getElementById('tour')?.scrollIntoView({ behavior: 'smooth' })}>3 分钟演示动线 →</button>
          </div>
          <div className="hero-stats">
            <div className="hero-stat"><b>{liveAgents.length} 个</b><span>智能体已上线</span></div>
            <div className="hero-stat"><b>600+</b><span>项自动化测试</span></div>
            <div className="hero-stat"><b>引用可溯</b><span>回答附知识库出处</span></div>
            <div className="hero-stat"><b>7×24</b><span>心跳监控值守</span></div>
          </div>
        </div>
      </header>

      <section className="section agents-section" id="agents">
        <div className="container">
          <div className="section-header">
            <div className="section-tag"><span className="section-tag-line"></span>智能体套件<span className="section-tag-line"></span></div>
            <h2 className="section-title">已上线的智能体套件</h2>
            <p className="section-desc">
              每个智能体专注一个制造环节，注册表统一调度，新环节智能体持续接入
            </p>
          </div>
          {liveAgents.length > 0 && (
            <div className="agents-grid live-row">
              {liveAgents.map((a) => {
                const pc = toHex(a.color || 'blue');
                return (
                  <div className="agent-card live-agent-card" key={a.id}
                       style={{ '--proj-color': pc, '--proj-soft': withAlpha(pc, 0.14), '--proj-glow': withAlpha(pc, 0.35) }}>
                    <div className="agent-header">
                      <div className="agent-avatar" style={{ background: `linear-gradient(135deg, ${withAlpha(pc, 0.55)}, ${pc})` }}>
                        <span>{a.emoji || '🤖'}</span>
                      </div>
                      <div>
                        <div className="agent-name">{a.name} <span className="suite-chip">套件 v1.0</span></div>
                        <div className="agent-role">{a.role}</div>
                      </div>
                      <span className="live-badge">已上线</span>
                    </div>
                    <p className="agent-desc">{a.desc}</p>
                    {/* 四步闭环：按注册表 id 读取演示剧本，未配置的智能体自动省略 */}
                    {AGENT_FLOWS[a.id] && (
                      <div className="agent-flow">
                        {AGENT_FLOWS[a.id].map((s, k) => (
                          <span className="agent-flow-step" key={k}>{s}{k < AGENT_FLOWS[a.id].length - 1 && <i>→</i>}</span>
                        ))}
                      </div>
                    )}
                    {Array.isArray(a.caps) && a.caps.length > 0 && (
                      <ul className="agent-capabilities">
                        {a.caps.map((c, j) => <li key={j}>{c}</li>)}
                      </ul>
                    )}
                    <div className="agent-footer">
                      <div className="agent-status online">
                        <span className="agent-status-dot"></span>运行中
                      </div>
                      <button className="btn btn-primary btn-sm" onClick={() => setActiveAgent(a)}>立即体验</button>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </section>

      {/* P1 包装升级：演示动线 —— 一条照着点就能讲的 3 分钟剧本，治"不好演示" */}
      <section className="section tour-section" id="tour">
        <div className="container">
          <div className="section-header">
            <div className="section-tag"><span className="section-tag-line"></span>演示动线<span className="section-tag-line"></span></div>
            <h2 className="section-title">3 分钟，看懂一家制造厂的 AI 供应商</h2>
            <p className="section-desc">从聊需求到看落地，三个真实系统串成一条演示线：方案怎么来、依据在哪查、能力怎么落地。</p>
          </div>
          <div className="tour-grid">
            {TOUR_STEPS.map((t) => (
              <div className="tour-card" key={t.no}>
                <div className="tour-no">{t.no}</div>
                <div className="tour-title">{t.title}</div>
                <p className="tour-desc">{t.desc}</p>
                {t.kind === 'agent' ? (
                  <button className="btn btn-primary btn-sm"
                          onClick={() => { const ag = liveAgents.find((x) => x.id === t.agentId); if (ag) setActiveAgent(ag); }}>
                    {t.cta}
                  </button>
                ) : (
                  <a className="btn btn-primary btn-sm" href={t.url} target="_blank" rel="noreferrer">{t.cta} ↗</a>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* P1 包装升级：行业场景与案例 —— 离线项目按部门场景收纳，未常驻转预约 */}
      <section className="section" id="scenarios">
        <div className="container">
          <div className="section-header">
            <div className="section-tag"><span className="section-tag-line"></span>行业场景<span className="section-tag-line"></span></div>
            <h2 className="section-title">行业场景与案例</h2>
            <p className="section-desc">案例按价值链环节分组，分组可后台增删改名；未常驻项目支持预约演示，随叫随起。</p>
          </div>
          {/* 分区展示与卡片渲染全在 Cases.jsx 一份，此处只负责把数据与回调传下去 */}
          <CaseGroups
            projects={displayAgents}
            categories={categories}
            detailIds={detailIds}
            isAdmin={isAdmin}
            onEdit={(a) => { setShowAdmin(false); setEditorProject(a); }}
            onDelete={deleteProject}
            onBook={setBookingFor}
            onDetail={setCaseDetailFor}
            onAdd={(cid) => { setShowAdmin(false); setEditorProject({ category: cid }); }}
            onScene={focusScenario}
          />
        </div>
      </section>

      <ArchitectureDiagram focusScene={focusScene} />

      {/* 知识问答的「这一步的边界」取自注册表元数据，不在前端另写一份 */}
      <KnowledgeQA agent={liveAgents.find((a) => a.id === 'kb-assistant')} />

      <footer className="footer">
        <LinkFooter isAdmin={isAdmin} token={token} />
        <div className="container">
          <div className="footer-bottom">
            <p>&copy; 2026 {displayTitle} 版权所有</p>
            <p>AI 驱动 · 智造未来</p>
          </div>
        </div>
      </footer>

      {showLogin && <AdminLoginModal onClose={() => setShowLogin(false)} onLogin={(t) => { setToken(t); setIsAdmin(true); }} />}
      {showAdmin && (
        <AdminPanel
          config={config}
          projects={projects}
          categories={categories}
          token={token}
          onClose={() => setShowAdmin(false)}
          onChange={fetchData}
          onAddProject={() => { setShowAdmin(false); setEditorProject({}); }}
          onEditProject={(p) => { setShowAdmin(false); setEditorProject(p); }}
        />
      )}
      {editorProject !== null && (
        <ProjectEditorModal
          project={editorProject}
          categories={categories}
          token={token}
          onClose={() => setEditorProject(null)}
          onSave={saveProject}
        />
      )}
      {/* A3 起：按注册表 ui 字段分流体验弹窗（qa=问答 / order=工单抽取 / recon=对账 / scenes=分镜 / 其余=方案生成表单） */}
      {activeAgent && (activeAgent.ui === 'qa'
        ? <AgentKB agent={activeAgent} onClose={() => setActiveAgent(null)} />
        : activeAgent.ui === 'order'
          ? <AgentOrder agent={activeAgent} onClose={() => setActiveAgent(null)} />
          : activeAgent.ui === 'recon'
            ? <AgentRecon agent={activeAgent} onClose={() => setActiveAgent(null)} />
            : activeAgent.ui === 'scenes'
              ? <AgentScenes agent={activeAgent} onClose={() => setActiveAgent(null)} />
              : <AgentPRD agent={activeAgent} onClose={() => setActiveAgent(null)} />)}
      {bookingFor !== null && (
        <DemoBooking
          projects={projects || []}
          preselect={bookingFor?.name || ''}
          onClose={() => setBookingFor(null)}
        />
      )}
      {caseDetailFor && (
        <CaseDetailModal
          project={caseDetailFor}
          onClose={() => setCaseDetailFor(null)}
          onBook={(p) => { setCaseDetailFor(null); setBookingFor(p); }}
        />
      )}
    </div>
  );
}

// 简单颜色变暗辅助
function adjustColor(hex, amount) {
  const num = parseInt(hex.replace('#', ''), 16);
  const r = Math.max(0, Math.min(255, (num >> 16) + amount));
  const g = Math.max(0, Math.min(255, ((num >> 8) & 0x00FF) + amount));
  const b = Math.max(0, Math.min(255, (num & 0x0000FF) + amount));
  return `#${((r << 16) | (g << 8) | b).toString(16).padStart(6, '0')}`;
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
