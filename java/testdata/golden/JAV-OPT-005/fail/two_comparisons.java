// java-kind: library

package com.example;

import java.util.Map;

public class TwoComparisons {
    public boolean both(Map<String, String> map, String first, String second) {
        return map.get(first) != null && map.get(second) == null;
    }
}
