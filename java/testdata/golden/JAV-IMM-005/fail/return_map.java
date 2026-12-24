// java-kind: library

package com.example;

import java.util.Map;

public class ReturnMap {
    private final Map<String, String> index;

    public ReturnMap(Map<String, String> index) {
        this.index = index;
    }

    public Map<String, String> index() {
        return index;
    }
}
