// java-kind: application

package com.example;

import java.util.List;

public class ApplicationKind {
    private final List<String> names;

    public ApplicationKind(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
