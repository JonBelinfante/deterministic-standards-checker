// java-kind: library

package com.example;

import java.util.Map;

public class AfterArrayDeclarator {
    private Map<String, String> first, second[], third;

    public boolean has(String key) {
        return third.get(key) != null;
    }
}
