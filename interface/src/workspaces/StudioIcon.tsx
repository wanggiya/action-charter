/** Line symbols from the Studio proposal. */
export function StudioIcon({kind}:{kind:'ask'|'data'|'plan'|'results'|'evidence'|'execute'}){
 return <svg width={kind==='execute'?16:20} height={kind==='execute'?16:20} viewBox="0 0 24 24"
  fill="none" stroke="currentColor" strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
  {kind==='ask'&&<path d="M4 5h16v11H9l-5 4z"/>}
  {kind==='data'&&<><ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3 3 7 3s7-1.3 7-3"/></>}
  {kind==='plan'&&<><circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="6" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M7.5 12h4c3 0 2-6 5-6M11.5 12c3 0 2 6 5 6"/></>}
  {kind==='results'&&<path d="M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14"/>}
  {kind==='evidence'&&<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6zM8.5 12l2.5 2.5 4.5-5"/>}
  {kind==='execute'&&<path d="M4 12h15m-6-6 6 6-6 6"/>}
 </svg>;
}
