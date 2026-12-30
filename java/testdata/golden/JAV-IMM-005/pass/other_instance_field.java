// java-kind: library

package com.example;

import java.util.List;

public class OtherInstanceField {
    private final List<String> names;

    public OtherInstanceField(List<String> names) {
        this.names = names;
    }

    public List<String> namesOf(OtherInstanceField other) {
        return other.names;
    }
}
