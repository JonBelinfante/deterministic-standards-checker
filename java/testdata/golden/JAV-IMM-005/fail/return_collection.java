// java-kind: library

package com.example;

import java.util.Collection;

public class ReturnCollection {
    private final Collection<String> names;

    public ReturnCollection(Collection<String> names) {
        this.names = names;
    }

    public Collection<String> names() {
        return names;
    }
}
