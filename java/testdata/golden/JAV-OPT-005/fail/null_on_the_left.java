// java-kind: library

package com.example;

import java.util.Map;

public class NullOnTheLeft {
    public boolean has(Map<String, String> map, String key) {
        return null != map.get(key);
    }

    public boolean missing(Map<String, String> map, String key) {
        return null == map.get(key);
    }
}
