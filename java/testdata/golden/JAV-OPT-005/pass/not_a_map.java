// java-kind: library

package com.example;

import java.util.List;

public class NotAMap {
    public boolean listed(List<String> items) {
        return items.get(0) != null;
    }

    public boolean cached(Cache cache, String key) {
        return cache.get(key) == null;
    }
}
