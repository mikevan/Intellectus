/** Opt-in temporal Witness events; independent of boundary equivalence records.
 * Times are decimal integer nanosecond strings to preserve exact precision.
 */
export interface TemporalEvent {
  run_id: string;
  process_id: number;
  sequence: number;
  monotonic_ns: string;
  wall_ns: string;
  thread_id: number;
  activity_id: string;
  activity_type: string;
  flow_instance: string | null;
  flow_definition: string | null;
  parent_activity: string | null;
  resource: string | null;
  event: 'start' | 'end';
  outcome?: 'return' | 'throw' | 'observed-exit';
  state: unknown;
}
