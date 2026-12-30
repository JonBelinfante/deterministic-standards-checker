// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ReturnsLocal {
    private final List<String> names;

    public ReturnsLocal(List<String> names) {
        this.names = names;
    }

    public List<String> fresh() {
        List<String> result = new ArrayList<>(names);
        return result;
    }

    public List<String> echo(List<String> given) {
        return given;
    }
}
