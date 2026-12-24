// java-kind: library

package com.example;

import java.util.Map;

public class QualifiedReceiver {
    public boolean next(Map<String, String> m, String key) {
        return m.next.get(key) != null;
    }

    public boolean other(Holder other, String key) {
        return other.m.get(key) != null;
    }
}
