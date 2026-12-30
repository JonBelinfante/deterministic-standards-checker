// java-kind: test
// Tests of ExpiringCache, with a fixed clock so that no test depends on the real time.

package com.example.cache;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.Optional;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;

final class ExpiringCacheTest {

  private static final Instant NOW = Instant.parse("2026-01-01T00:00:00Z");

  private final Clock clock = Clock.fixed(NOW, ZoneOffset.UTC);

  @Test
  void find_returnsAValueThatHasNotExpired() {
    ExpiringCache<String> cache = new ExpiringCache<>(Duration.ofMinutes(1), clock);
    cache.put("colour", "green");
    assertEquals(Optional.of("green"), cache.find("colour"));
  }

  @Test
  void find_returnsNothingForAnExpiredValue() {
    ExpiringCache<String> cache = new ExpiringCache<>(Duration.ZERO, clock);
    cache.put("colour", "green");
    assertEquals(Optional.empty(), cache.find("colour"));
  }

  @Test
  void evictExpired_removesTheExpiredEntries() {
    ExpiringCache<String> cache = new ExpiringCache<>(Duration.ZERO, clock);
    cache.put("colour", "green");
    cache.evictExpired();
    assertEquals(0, cache.countEntries());
  }
}
