import { AlertTriangle, BookOpenCheck, PhoneCall } from 'lucide-react'

export default function Terms() {
  return (
    <article className="legal-page">
      <span className="eyebrow">Legal · Terms</span>
      <h1 className="page-title">A practice conversation, not a property verification service.</h1>
      <p className="legal-updated">Effective date: 28 December 2026 · Prototype terms</p>
      <div className="legal-callout warning"><AlertTriangle size={19} /><p>Ask for the Title is an educational simulation. It does not inspect land, authenticate a title or determine whether a real seller or transaction is fraudulent.</p></div>
      <section><h2><BookOpenCheck size={18} /> Educational purpose</h2><p>The Broker, plot, price and transaction in this experience are fictional. The role-play is designed to help a caller practise asking questions and recognising situations that deserve independent checks. The red-flag rules are educational prompts, not a legal test or fraud-detection guarantee.</p></section>
      <section><h2><PhoneCall size={18} /> Use of the telephone service</h2><p>You may interrupt the Broker, ask questions or end the call. The service may use automated speech recognition, generated speech and AI-generated responses. Do not provide passwords, account details, national identification numbers, payment credentials or confidential information.</p><p>Telephone and SMS charges may be applied by your provider. The service is not an emergency line and does not provide transaction support.</p></section>
      <section><h2>Not legal, financial or survey advice</h2><p>Nothing on this site or in the call constitutes legal advice, a title search, a survey report, a valuation or an instruction to buy or not buy a specific property. Before any real land transaction, independently verify the register and documents with the relevant Ugandan authorities and seek advice from qualified legal and land-survey professionals.</p></section>
      <section><h2>Accuracy and availability</h2><p>The prototype is provided on an experimental basis. Speech recognition can misunderstand a caller, model output can be inaccurate, network services can fail, and the example’s scripted excuses do not reflect every real-world situation. The operator may suspend or change the service during development.</p></section>
      <section><h2>Acceptable use</h2><p>Do not use the service to harass others, impersonate a real broker or owner, submit another person’s data without permission, interfere with the service or attempt to access the private dashboard without authorisation.</p></section>
      <section><h2>Liability and changes</h2><p>To the extent permitted by applicable law, the prototype is provided without warranties. Nothing in these terms excludes rights or liabilities that cannot lawfully be excluded. The operator may update these terms when the service changes.</p></section>
      <section><h2>Contact</h2><p>For general project feedback, use the project issue tracker. Do not publish personal information or sensitive security reports there.</p><a className="text-link" href="https://github.com/PerezChris99/Ask-for-the-title/issues" target="_blank" rel="noreferrer">Project feedback on GitHub ↗</a></section>
    </article>
  )
}
