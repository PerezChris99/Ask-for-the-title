import { ArrowUpRight } from 'lucide-react'

const endingClass = {
  CAUGHT_IT: 'tag-success',
  HALF_CAUGHT: 'tag-warning',
  SCAMMED: 'tag-danger',
  WALKED_AWAY: 'tag-neutral',
}

export default function CallRow({ call, onOpen }) {
  return (
    <tr>
      <td>
        <button className="table-link" type="button" onClick={() => onOpen(call.id)}>
          #{call.id} <ArrowUpRight size={12} />
        </button>
        <small className="table-sub">{call.call_sid}</small>
      </td>
      <td>{call.caller_phone || '—'}</td>
      <td>{call.turns}</td>
      <td>{call.flags_caught}/8</td>
      <td><span className={`status-tag ${endingClass[call.ending] || 'tag-neutral'}`}>{call.ending || 'In progress'}</span></td>
      <td>{new Date(call.created_at).toLocaleString()}</td>
    </tr>
  )
}
