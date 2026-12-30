// java-kind: library

package com.example;

import java.util.List;

public class ReturnList {
    private final List<String> names;

    public ReturnList(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
