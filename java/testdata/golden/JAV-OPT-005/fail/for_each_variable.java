// java-kind: library

package com.example;

import java.util.List;
import java.util.Map;

public class ForEachVariable {
    public boolean has(List<Map<String, String>> maps, String key) {
        for (Map<String, String> m : maps) {
            if (m.get(key) != null) {
                return true;
            }
        }
        return false;
    }
}
