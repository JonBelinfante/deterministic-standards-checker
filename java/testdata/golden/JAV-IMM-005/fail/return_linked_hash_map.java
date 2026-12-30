// java-kind: library

package com.example;

import java.util.LinkedHashMap;

public class ReturnLinkedHashMap {
    private final LinkedHashMap<String, String> index;

    public ReturnLinkedHashMap(LinkedHashMap<String, String> index) {
        this.index = index;
    }

    public LinkedHashMap<String, String> index() {
        return index;
    }
}
