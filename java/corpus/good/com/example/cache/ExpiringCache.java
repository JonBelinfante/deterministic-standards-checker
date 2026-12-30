// java-kind: library
// A library with a small cache whose entries stop being returned after a fixed time.

package com.example.cache;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Keeps values for a limited time.
 *
 * @param <T> the type of the cached values
 */
public final class ExpiringCache<T> {

  private final Map<String, CachedValue<T>> entries = new ConcurrentHashMap<>();
  private final Duration timeToLive;
  private final Clock clock;

  private record CachedValue<V>(V value, Instant expiresAt) {}

  /**
   * Creates a cache.
   *
   * @param timeToLive how long an entry stays valid
   * @param clock the clock that says what time it is
   */
  public ExpiringCache(Duration timeToLive, Clock clock) {
    this.timeToLive = timeToLive;
    this.clock = clock;
  }

  /**
   * Stores a value under a key, replacing any value already there.
   *
   * @param key the key
   * @param value the value to keep
   */
  public void put(String key, T value) {
    entries.put(key, new CachedValue<>(value, clock.instant().plus(timeToLive)));
  }

  /**
   * Finds a value that has not expired.
   *
   * @param key the key to look for
   * @return the value, or an empty result if there is none or it has expired
   */
  public Optional<T> find(String key) {
    return Optional.ofNullable(entries.get(key))
        .filter(cached -> cached.expiresAt().isAfter(clock.instant()))
        .map(CachedValue::value);
  }

  /** Removes the entries that have expired. */
  public void evictExpired() {
    Instant now = clock.instant();
    entries.values().removeIf(cached -> !cached.expiresAt().isAfter(now));
  }

  /**
   * Counts the entries, expired ones included.
   *
   * @return the number of entries
   */
  public int countEntries() {
    return entries.size();
  }
}
