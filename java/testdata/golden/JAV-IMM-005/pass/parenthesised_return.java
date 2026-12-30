// java-kind: library

package com.example;

import java.util.List;

public class ParenthesisedReturn {
    private final List<String> names;

    public ParenthesisedReturn(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return (names);
    }
}
