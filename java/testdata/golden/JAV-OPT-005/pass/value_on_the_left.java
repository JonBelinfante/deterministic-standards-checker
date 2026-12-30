// java-kind: library

package com.example;

import java.util.Map;

public class ValueOnTheLeft {
    public boolean same(Map<String, String> map, String key, String expected) {
        return expected == map.get(key);
    }

    public boolean different(Map<String, String> map, String key, String expected) {
        return expected != map.get(key);
    }
}
