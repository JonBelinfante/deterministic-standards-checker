// java-kind: library

package com.example;

import java.util.List;

public class ReturnThisField {
    private final List<String> names;

    public ReturnThisField(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return this.names;
    }
}
