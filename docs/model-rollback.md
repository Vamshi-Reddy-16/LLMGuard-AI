# Champion, challenger and rollback

Only validated local model records can be activated. Activation archives the
previous active version and atomically updates a model-name pointer. The
previous version is retained for audit, but must be revalidated before a
rollback activation; a failed load or invalid artifact must not partially
change the active pointer. Shadow/challenger inference is offline-only and
cannot authorize tools or block the champion request.
