import { useEffect, useState } from 'react'
import { Activity, ArrowDown, ArrowUp, BarChart3, PhoneCall, RefreshCw, ShieldCheck, X } from 'lucide-react'
import {
  Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer,
  Tooltip, XAxis, YAxis,
} from 'recharts'
import api from '../services/api.js'
import { useCalls } from '../hooks/useCalls.js'
import CallRow from '../components/CallRow.jsx'

const chartColours = ['#22c55e', '#ffd54f', '#ef4444', '#4fc3f7']

function DetailPanel({ detail, onClose }) {
  if (!detail) return null
  return (
    <div className="detail-backdrop" role="presentation" onClick={onClose}>
      <aside className="detail-panel" role="dialog" aria-modal="true" aria-label="Call detail" onClick={(event) => event.stopPropagation()}>
        <div className="detail-head">
          <div><span className="eyebrow">Call record #{detail.id}</span><h2>Conversation detail</h2></div>
          <button className="icon-button" type="button" aria-label="Close detail" onClick={onClose}><X size={18} /></button>
        </div>
        <div className="detail-meta">
          <span>{detail.caller_phone || 'Caller masked'}</span><span>{detail.ending || 'In progress'}</span>
          <span>{detail.flags_caught}/8 checks caught</span>
        </div>
        <div className="detail-section">
          <h3>Red flags</h3>
          {detail.red_flags?.map((flag) => (
            <div className="detail-flag" key={flag.code}>
              <span className={flag.caught ? 'flag-state caught' : 'flag-state missed'}>{flag.caught ? 'Caught' : 'Missed'}</span>
              <div><strong>{flag.code}</strong><small>{flag.evidence || 'No caller evidence recorded.'}</small></div>
            </div>
          ))}
        </div>
        <div className="detail-section">
          <h3>Conversation</h3>
          <div className="transcript">
            {detail.conversation?.map((turn, index) => (
              <div className={`transcript-turn turn-${turn.speaker}`} key={`${turn.turn_number}-${index}`}>
                <small>{turn.speaker}</small><p>{turn.text}</p>
              </div>
            ))}
          </div>
        </div>
        {detail.debrief && <div className="detail-section"><h3>Debrief delivered</h3><p className="detail-debrief">{detail.debrief}</p></div>}
      </aside>
    </div>
  )
}

export default function CallLog() {
  const [page, setPage] = useState(1)
  const { items, total, pages, loading, error, refresh } = useCalls(page, 20)
  const [summary, setSummary] = useState(null)
  const [detail, setDetail] = useState(null)
  const [detailError, setDetailError] = useState('')

  async function loadSummary() {
    try {
      const { data } = await api.get('/api/dashboard/summary')
      setSummary(data)
    } catch {
      setSummary(null)
    }
  }

  useEffect(() => { loadSummary() }, [])

  async function openCall(id) {
    setDetailError('')
    try {
      const { data } = await api.get(`/api/calls/${id}`)
      setDetail(data)
    } catch {
      setDetailError('The selected call could not be loaded.')
    }
  }

  async function refreshAll() {
    await Promise.all([refresh(), loadSummary()])
  }

  const distribution = summary
    ? Object.entries(summary.ending_distribution || {}).map(([name, value]) => ({ name, value }))
    : []
  const missed = summary?.top_missed_flags || []

  return (
    <div className="dashboard-page">
      <div className="dashboard-heading">
        <div><span className="eyebrow">Private operations</span><h1 className="page-title">Call intelligence.</h1><p className="page-subtitle">A protected view of conversations, outcomes and missed checks.</p></div>
        <button type="button" className="btn btn-ghost" onClick={refreshAll}><RefreshCw size={15} /> Refresh data</button>
      </div>

      <section className="metric-grid">
        <article className="metric-card"><span className="metric-icon"><PhoneCall size={17} /></span><small>Total calls</small><strong>{summary?.total_calls ?? '—'}</strong><span>Recorded sessions</span></article>
        <article className="metric-card"><span className="metric-icon blue"><Activity size={17} /></span><small>Completed outcomes</small><strong>{summary?.ended_calls ?? '—'}</strong><span>Calls with a locked ending</span></article>
        <article className="metric-card"><span className="metric-icon yellow"><ShieldCheck size={17} /></span><small>Flags caught</small><strong>{summary?.flags_caught ?? '—'}</strong><span>Questions that exposed a gap</span></article>
        <article className="metric-card"><span className="metric-icon neutral"><BarChart3 size={17} /></span><small>Flag records</small><strong>{summary?.flag_rows ?? '—'}</strong><span>Across recorded calls</span></article>
      </section>

      <section className="dashboard-charts">
        <article className="surface chart-card">
          <div className="chart-head"><div><span className="eyebrow">Outcome breakdown</span><h2 className="section-heading">Ending distribution</h2></div></div>
          {distribution.length ? (
            <div className="chart-layout">
              <ResponsiveContainer width="100%" height={220}>
                <PieChart>
                  <Pie data={distribution} dataKey="value" nameKey="name" innerRadius={58} outerRadius={88} paddingAngle={3}>
                    {distribution.map((entry, index) => <Cell key={entry.name} fill={chartColours[index % chartColours.length]} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
              <div className="chart-legend">{distribution.map((entry, index) => <div key={entry.name}><i style={{ background: chartColours[index % chartColours.length] }} /><span>{entry.name.replaceAll('_', ' ')}</span><strong>{entry.value}</strong></div>)}</div>
            </div>
          ) : <div className="chart-empty">No ending data has been recorded yet.</div>}
        </article>
        <article className="surface chart-card">
          <div className="chart-head"><div><span className="eyebrow">Learning signals</span><h2 className="section-heading">Most missed checks</h2></div></div>
          {missed.length ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={missed} layout="vertical" margin={{ top: 4, right: 12, bottom: 4, left: 6 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" allowDecimals={false} />
                <YAxis type="category" dataKey="code" width={145} tick={{ fontSize: 10 }} />
                <Tooltip />
                <Bar dataKey="count" radius={[0, 8, 8, 0]} fill="#4fc3f7" />
              </BarChart>
            </ResponsiveContainer>
          ) : <div className="chart-empty">Missed-check analytics will appear after calls are recorded.</div>}
        </article>
      </section>

      <section className="surface call-table-card">
        <div className="table-head">
          <div><span className="eyebrow">Conversation records</span><h2 className="section-heading">Recent calls <span className="table-total">{total}</span></h2></div>
          <span className="private-note"><ShieldCheck size={13} /> Private data · masked numbers</span>
        </div>
        {error && <div className="inline-error" role="alert">{error}</div>}
        {detailError && <div className="inline-error" role="alert">{detailError}</div>}
        {loading ? <div className="empty-state">Loading call records…</div> : items.length ? (
          <>
            <div className="table-scroll">
              <table className="call-table">
                <thead><tr><th>Call</th><th>Caller</th><th>Turns</th><th>Flags</th><th>Outcome</th><th>Created</th></tr></thead>
                <tbody>{items.map((call) => <CallRow key={call.id} call={call} onOpen={openCall} />)}</tbody>
              </table>
            </div>
            <div className="pagination">
              <span>Page {page} of {Math.max(pages, 1)}</span>
              <div>
                <button className="btn btn-ghost" type="button" disabled={page <= 1} onClick={() => setPage((value) => Math.max(1, value - 1))}><ArrowUp size={14} /> Newer</button>
                <button className="btn btn-ghost" type="button" disabled={page >= pages} onClick={() => setPage((value) => Math.min(pages, value + 1))}>Older <ArrowDown size={14} /></button>
              </div>
            </div>
          </>
        ) : <div className="empty-state"><PhoneCall size={24} /><h3>No calls yet</h3><p>When the Twilio number receives a call, the outcome will appear here.</p></div>}
      </section>
      <DetailPanel detail={detail} onClose={() => setDetail(null)} />
    </div>
  )
}
