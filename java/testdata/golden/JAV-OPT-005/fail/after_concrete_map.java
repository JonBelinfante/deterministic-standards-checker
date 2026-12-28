// java-kind: library

package com.example;

import java.util.HashMap;
import java.util.Map;

public class AfterConcreteMap {
    private Map<String, String> early;
    private HashMap<String, String> middle;
    private Map<String, String> late;

    public boolean hasEarly(String key) {
        return early.get(key) != null;
    }

    public boolean hasMiddle(String key) {
        return middle.get(key) != null;
    }

    public boolean hasLate(String key) {
        return late.get(key) != null;
    }
}
