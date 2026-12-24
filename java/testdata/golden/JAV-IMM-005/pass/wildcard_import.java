// java-kind: library

package com.example;

import java.util.*;

public class WildcardImport {
    private final List<String> names;

    public WildcardImport(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
