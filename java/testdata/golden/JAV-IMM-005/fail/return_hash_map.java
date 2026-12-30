// java-kind: library

package com.example;

import java.util.HashMap;

public class ReturnHashMap {
    private final HashMap<String, String> index;

    public ReturnHashMap(HashMap<String, String> index) {
        this.index = index;
    }

    public HashMap<String, String> index() {
        return index;
    }
}
