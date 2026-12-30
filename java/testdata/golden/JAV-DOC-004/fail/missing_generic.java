// java-kind: library

package com.example;

import java.util.List;

/** Holder. */
public class MissingGeneric {
    /** Lists the names. */
    public List<String> names() {
        return List.of();
    }
}
