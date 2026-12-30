// java-kind: library

package com.example;

import java.util.LinkedHashSet;

public class ReturnLinkedHashSet {
    private final LinkedHashSet<String> names;

    public ReturnLinkedHashSet(LinkedHashSet<String> names) {
        this.names = names;
    }

    public LinkedHashSet<String> names() {
        return names;
    }
}
