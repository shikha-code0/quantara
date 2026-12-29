import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api";

/**
 * Custom hook to load a simulation run (or the most recent run if no ID is passed),
 * handle live playback stepping over REAL backend ExecutionEvent records, and
 * trigger live chaos injections against the backend.
 */
export function useSimulation(runId) {
  const [simulation, setSimulation] = useState(null);
  const [runs, setRuns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [injecting, setInjecting] = useState(false);
  const [error, setError] = useState("");
  const [visibleStep, setVisibleStep] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);

  const loadRuns = useCallback(async () => {
    const list = await api.listSimulations();
    const safeList = Array.isArray(list) ? list : [];
    setRuns(safeList);
    return safeList;
  }, []);

  const loadSimulation = useCallback(
    async (targetId) => {
      setLoading(true);
      setError("");
      try {
        const list = await loadRuns();
        const idToFetch = targetId || runId || list[0]?.id;
        if (!idToFetch) {
          setSimulation(null);
          setVisibleStep(0);
          return;
        }
        const detail = await api.getSimulation(idToFetch);
        setSimulation(detail);
        setVisibleStep(detail.events?.length || 0);
        setIsPlaying(false);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    },
    [loadRuns, runId]
  );

  useEffect(() => {
    loadSimulation(runId);
  }, [loadSimulation, runId]);

  useEffect(() => {
    if (!isPlaying || !simulation?.events?.length) return;
    if (visibleStep >= simulation.events.length) {
      setIsPlaying(false);
      return;
    }
    const timer = setTimeout(() => {
      setVisibleStep((prev) => Math.min(prev + 1, simulation.events.length));
    }, 650);
    return () => clearTimeout(timer);
  }, [isPlaying, visibleStep, simulation]);

  const injectChaos = useCallback(
    async (eventType) => {
      if (!simulation?.id) return;
      setInjecting(true);
      setError("");
      try {
        const updated = await api.injectChaos(simulation.id, eventType);
        setSimulation(updated);
        setVisibleStep(1);
        setIsPlaying(true);
        await loadRuns();
      } catch (err) {
        setError(err.message);
      } finally {
        setInjecting(false);
      }
    },
    [simulation, loadRuns]
  );

  const startReplay = useCallback(() => {
    if (!simulation?.events?.length) return;
    setVisibleStep(1);
    setIsPlaying(true);
  }, [simulation]);

  const pauseReplay = useCallback(() => setIsPlaying(false), []);

  const showAll = useCallback(() => {
    setIsPlaying(false);
    setVisibleStep(simulation?.events?.length || 0);
  }, [simulation]);

  const stepForward = useCallback(() => {
    setIsPlaying(false);
    setVisibleStep((prev) => Math.min(prev + 1, simulation?.events?.length || 0));
  }, [simulation]);

  return {
    simulation,
    runs,
    loading,
    injecting,
    error,
    visibleStep,
    isPlaying,
    loadSimulation,
    injectChaos,
    startReplay,
    pauseReplay,
    stepForward,
    showAll,
  };
}
