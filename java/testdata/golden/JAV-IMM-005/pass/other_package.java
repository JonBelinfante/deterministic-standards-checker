// java-kind: library

package com.example;

import com.example.util.List;

public class OtherPackage {
    private final List<String> names;

    public OtherPackage(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
