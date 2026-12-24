// java-kind: library

package com.example;

import java.util.Map;

public class IntBesideMap {
    private int count;

    public boolean full(Map<String, Integer> map, String key) {
        return map.get(key) == count;
    }

    public boolean empty(int total) {
        return count == 0 && total == 0;
    }
}
