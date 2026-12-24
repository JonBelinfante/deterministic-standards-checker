// java-kind: library

package com.example;

public class QualifiedReturnType {
    private final java.util.List<String> names;

    public QualifiedReturnType(java.util.List<String> names) {
        this.names = names;
    }

    public java.util.List<String> names() {
        return names;
    }
}
