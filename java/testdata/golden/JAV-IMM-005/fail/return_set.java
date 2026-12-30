// java-kind: library

package com.example;

import java.util.Set;

public class ReturnSet {
    private final Set<String> names;

    public ReturnSet(Set<String> names) {
        this.names = names;
    }

    public Set<String> names() {
        return names;
    }
}
