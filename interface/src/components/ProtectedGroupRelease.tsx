import {useState} from 'react';
import {z} from 'zod';
import {downloadBlob} from '../lib/report-document';
import {ChartPlot} from './ChartPlot';

const releaseSchema = z.object({
  source_sha256: z.string(),
  group_by: z.array(z.string()),
  minimum_cell_size: z.number(),
}).and(z.discriminatedUnion('status', [
  z.object({status: z.literal('withheld'), denominator: z.null(), groups: z.tuple([])}),
  z.object({status: z.literal('released'), denominator: z.number(), groups: z.array(
    z.object({key: z.array(z.string()), row_count: z.number(), proportion: z.number().nullable()})
  )}),
]));

export function ProtectedGroupRelease() {
  const [digest, setDigest] = useState('');
  const [saved, setSaved] = useState<{release:z.infer<typeof releaseSchema>;report_markdown?:string} | null>(null);
  const release = saved?.release;
  const report = saved?.report_markdown;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function load() {
    const source = digest.trim().toLowerCase();
    setBusy(true);
    setSaved(null);
    setError('');
    try {
      const response = await fetch('/api/v1/analysis/protected-release', {
        method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({source_sha256: source}),
      });
      if (!response.ok) throw new Error('Release unavailable');
      const result = z.object({release:releaseSchema,report_markdown:z.string().optional()}).parse(await response.json());
      if (result.release.source_sha256 !== source) throw new Error('Source mismatch');
      setSaved(result);
    } catch {
      setError('No verified protected release could be opened for this source.');
    } finally {
      setBusy(false);
    }
  }

  return <section aria-label="Protected group counts">
    <h3>Protected group counts</h3>
    <form onSubmit={event => {event.preventDefault(); void load();}}>
      <label>Source SHA-256 <input value={digest} disabled={busy} onChange={event => {
        setDigest(event.target.value);
        setSaved(null);
        setError('');
      }}/></label>
      <button type="submit" disabled={busy || !/^[a-f0-9]{64}$/i.test(digest.trim())}>
        {busy ? 'Opening…' : 'Open saved release'}
      </button>
    </form>
    {error && <p role="alert">{error}</p>}
    {release && <article>
      <p>Minimum cell size {release.minimum_cell_size}</p>
      <button type="button" onClick={() => downloadBlob(
        new Blob([JSON.stringify(release, null, 2)], {type: 'application/json'}),
        'protected-group-counts.json',
      )}>Download protected counts</button>
      {report && <button type="button" onClick={() => downloadBlob(
        new Blob([report], {type: 'text/markdown;charset=utf-8'}),
        'protected-group-counts.md',
      )}>Download protected report</button>}
      {release.status === 'withheld' ? <p role="status">Withheld under the small-cell rule.</p> :
        <><div className="result-table-scroll"><table><thead><tr>
          {release.group_by.map(field => <th key={field} scope="col">{field}</th>)}
          <th scope="col">Rows</th><th scope="col">Share</th>
        </tr></thead><tbody>{release.groups.map(group => <tr key={JSON.stringify(group.key)}>
          {group.key.map((value, index) => <td key={index}>{value}</td>)}
          <td>{group.row_count.toLocaleString()}</td>
          <td>{group.proportion === null ? 'Unavailable' : `${(100 * group.proportion).toFixed(2)}%`}</td>
        </tr>)}</tbody></table></div>
        {release.groups.length > 0 && <details>
          <summary>Protected chart</summary>
          {release.groups.length > 30 && <p>Showing the first 30 released groups. The table and report include all released groups.</p>}
          <ChartPlot kind="bar" x="Group" y="Share of released rows" valueFormat="percent"
            values={release.groups.slice(0,30).flatMap((group,index)=>group.proportion===null?[]:[{
              label:group.key.join(' / '),value:100*group.proportion,x:index,index,members:[],
              facts:[['Rows',group.row_count],['Denominator',release.denominator]],
            }])}/>
        </details>}</>}
    </article>}
  </section>;
}
