import { useMemo } from 'react'
import { useSearchParams } from 'react-router-dom'

const endings = {
  CAUGHT_IT: {
    title: 'You caught it.',
    summary: 'You slowed the conversation down and asked the questions that matter.',
    tone: 'success',
  },
  HALF_CAUGHT: {
    title: 'You caught some of it.',
    summary: 'You challenged a few claims. There are still checks worth making before any decision.',
    tone: 'warning',
  },
  SCAMMED: {
    title: 'You were close to paying.',
    summary: 'This was a practice run. Use the checklist to slow down the next real conversation.',
    tone: 'danger',
  },
  WALKED_AWAY: {
    title: 'You walked away.',
    summary: 'Walking away is also a win when something does not add up.',
    tone: 'success',
  },
}

export const redFlags = [
  { code: 'NO_TITLE_IN_HAND', label: 'The title is not available to inspect', detail: 'Do not rely on a promise that the title will arrive later.' },
  { code: 'NO_SURVEY', label: 'The survey plan has not been produced', detail: 'Check boundaries and measurements independently.' },
  { code: 'NO_SELLER_ID', label: 'The seller’s identity is not confirmed', detail: 'Confirm the owner and the person authorised to sell.' },
  { code: 'PRICE_TOO_LOW', label: 'The asking price needs independent context', detail: 'An unusually low price is a reason to pause and verify.' },
  { code: 'URGENCY_PRESSURE', label: 'You are being pushed to decide today', detail: 'A deadline is not a substitute for due diligence.' },
  { code: 'NO_SITE_VISIT', label: 'You have not inspected the actual land', detail: 'Visit and confirm the parcel and its boundaries.' },
  { code: 'CASH_ONLY', label: 'Payment is being pushed without safe records', detail: 'Do not make informal payments before verification.' },
  { code: 'SELLER_NOT_PRESENT', label: 'The owner is unavailable to meet', detail: 'Verify the owner’s consent and authority to sell.' },
]

export function useDebrief() {
  const [params] = useSearchParams()
  const endingCode = (params.get('ending') || 'WALKED_AWAY').toUpperCase()
  return useMemo(() => ({
    endingCode,
    ending: endings[endingCode] || endings.WALKED_AWAY,
    flags: redFlags,
  }), [endingCode])
}
