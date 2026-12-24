// java-kind: library

package com.example;

import java.util.TreeMap;

public class ReturnTreeMap {
    private final TreeMap<String, String> index;

    public ReturnTreeMap(TreeMap<String, String> index) {
        this.index = index;
    }

    public TreeMap<String, String> index() {
        return index;
    }
}
