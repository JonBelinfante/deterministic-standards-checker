// java-kind: library

package com.example;

import java.util.List;

public class TwoNullsInMethod {
    public List<String> find(String key) {
        if (key.isEmpty()) {
            return null;
        }
        return null;
    }
}
