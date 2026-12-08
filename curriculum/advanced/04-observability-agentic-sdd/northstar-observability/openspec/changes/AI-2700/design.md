# Design

A write transaction atomically appends the authoritative mutation and its outbox record. An independent reader reconciles delivery against the committed SQLite population and evaluates the approval at commit time. Diagnostic instrumentation produces a separate expected-operation census and exports sanitized spans.

The verifier binds the result to Git object bytes, the active manifest and policy, a half-open window, and the actual inputs. Diagnostic outages reduce trace completeness independently of the authorization disposition. Model quality is evaluated by revision and protected slice.
