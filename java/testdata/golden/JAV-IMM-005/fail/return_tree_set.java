// java-kind: library

package com.example;

import java.util.TreeSet;

public class ReturnTreeSet {
    private final TreeSet<String> names;

    public ReturnTreeSet(TreeSet<String> names) {
        this.names = names;
    }

    public TreeSet<String> names() {
        return names;
    }
}
