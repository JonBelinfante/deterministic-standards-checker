// java-kind: library

package com.example;

import java.util.HashMap;
import java.util.TreeMap;

public class ConcreteMapTypes {
    public boolean hashed(HashMap<String, String> map, String key) {
        return map.get(key) != null;
    }

    public boolean sorted(TreeMap<String, String> map, String key) {
        return map.get(key) == null;
    }

    public boolean inferred(String key) {
        var map = new HashMap<String, String>();
        return map.get(key) != null;
    }
}
