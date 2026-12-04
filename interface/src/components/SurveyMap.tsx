import {lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState} from 'react';
import {exposureGeometrySchema} from '../lib/exposure-map';
import {loadSpatial, type SpatialScope} from '../lib/spatial-view';

const InteractiveMap = lazy(() => import('./InteractiveExposureMap'));

export function SurveyMap({preview, recommendation, digest, scope, outputPath}: {
  preview: unknown;
  recommendation: Record<string, unknown>;
  digest: unknown;
  scope: SpatialScope | null;
  outputPath?: string;
}) {
  const [loaded, setLoaded] = useState<{geometry:unknown;sourceCrs:string|null}|null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const automaticLoad = useRef<ReturnType<typeof readPreview> | null>(null);
  const runId = scope?.run_id;
  const planSha = scope?.plan_sha256;
  const chatId = scope?.conversation_id;
  const stepId = scope?.step_id;
  const readPreview = useCallback(async () => {
    if (!runId || !planSha || !chatId || !stepId) throw new Error('Saved run scope is unavailable.');
    const result = await loadSpatial({run_id:runId,plan_sha256:planSha,conversation_id:chatId,step_id:stepId}, {mode:'vector'});
    if (result.kind !== 'vector' || (outputPath ? result.source !== outputPath : result.source_sha256 !== digest) ||
        !exposureGeometrySchema.safeParse(result.spatial_preview).success) {
      throw new Error('The API did not return a verified drawing preview.');
    }
    return {geometry:result.spatial_preview,sourceCrs:result.source_crs};
  }, [runId, planSha, chatId, stepId, outputPath, digest]);
  useEffect(() => {
    if (!outputPath || !runId || !planSha || !chatId || !stepId) return;
    let active = true;
    setLoading(true);
    automaticLoad.current ??= readPreview();
    void automaticLoad.current.then(
      result => { if (active) setLoaded(result); },
      failure => { if (active) setError(failure instanceof Error ? failure.message : 'Drawing preview unavailable'); },
    ).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [outputPath, runId, planSha, chatId, stepId, readPreview]);
  const parsed = useMemo(() => exposureGeometrySchema.safeParse(preview ?? loaded?.geometry), [preview, loaded]);
  const candidate = recommendation.candidate;
  const key = typeof digest === 'string' && /^[0-9a-f]{64}$/.test(digest) && candidate === 'EPSG:25830'
    ? `actioncharter:survey-crs:v1:${digest}:${candidate}` : null;
  const [confirmed, setConfirmed] = useState(() => {
    try { return Boolean(outputPath || (key && localStorage.getItem(key) === 'confirmed')); }
    catch { return false; }
  });
  const [unavailable, setUnavailable] = useState(false);
  const fallback = useCallback(() => setUnavailable(true), []);
  const geometry = useMemo(() => parsed.success
    ? {...parsed.data, georeference: confirmed ? parsed.data.georeference : undefined} : null, [parsed, confirmed]);
  const select = (value: boolean) => {
    setConfirmed(value);
    setUnavailable(false);
    if (!key) return;
    try {
      if (value) localStorage.setItem(key, 'confirmed');
      else localStorage.removeItem(key);
    } catch { /* The choice still applies for this view. */ }
  };
  const canLoad = Boolean(outputPath || key);
  if (!geometry || !canLoad || !parsed.success || !parsed.data.georeference) {
    return <section aria-label="Survey drawing preview">
      <p>{outputPath ? (loading ? 'Checking the GeoPackage against the saved conversion evidence…' : 'The map uses the GeoPackage recorded in this conversion.')
        : key ? 'This run saved a CRS recommendation. Load the drawing from the exact recorded source to see its preview.'
        : 'A source-backed CRS and drawing preview are unavailable for this DXF.'}</p>
      {canLoad && scope && (!outputPath || error) && <button type="button" disabled={loading} onClick={async () => {
        setLoading(true);
        setError('');
        try {
          setLoaded(await readPreview());
        } catch (failure) { setError(failure instanceof Error ? failure.message : 'Drawing preview unavailable'); }
        finally { setLoading(false); }
      }}>{loading ? 'Checking drawing…' : outputPath ? 'Retry map preview' : 'Load verified drawing'}</button>}
      {error && <p role="alert">{error}</p>}
    </section>;
  }
  return <section aria-label="DXF drawing preview">
    <p>{outputPath ? `Verified GeoPackage · ${loaded?.sourceCrs ?? 'CRS unavailable'}` : confirmed ? 'Display CRS confirmed in this browser: EPSG:25830.'
      : 'CRS unconfirmed. Showing the drawing in its local coordinate grid.'}</p>
    {!outputPath && <button type="button" onClick={() => select(!confirmed)}>
      {confirmed ? 'Clear CRS confirmation' : 'Confirm EPSG:25830 for display'}
    </button>}
    {unavailable ? <p role="status">Interactive drawing preview is unavailable.</p>
      : <Suspense fallback={<p role="status">Loading drawing preview…</p>}>
        <InteractiveMap geometry={geometry} rows={null} survey onUnavailable={fallback}/>
      </Suspense>}
    <p>{outputPath ? 'Sampled and simplified lines from the converted file.' :
      'Sampled and simplified lines. Confirmation is saved in this browser for the exact drawing and applies to display only.'}</p>
  </section>;
}
