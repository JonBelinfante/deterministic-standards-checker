// java-kind: library

package com.example;

import java.util.Map;

public class InIfCondition {
    public void show(Map<String, String> map, String key) {
        if (map.get(key) != null) {
            print(key);
        }
    }
}
