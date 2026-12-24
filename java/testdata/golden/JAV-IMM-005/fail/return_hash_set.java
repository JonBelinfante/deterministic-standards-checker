// java-kind: library

package com.example;

import java.util.HashSet;

public class ReturnHashSet {
    private final HashSet<String> names;

    public ReturnHashSet(HashSet<String> names) {
        this.names = names;
    }

    public HashSet<String> names() {
        return names;
    }
}
