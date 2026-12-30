// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class CastReturn {
    private final ArrayList<String> names;

    public CastReturn(ArrayList<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return (List<String>) names;
    }
}
