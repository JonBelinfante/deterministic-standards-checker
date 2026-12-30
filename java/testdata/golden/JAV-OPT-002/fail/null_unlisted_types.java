// java-kind: library

package com.example;

import java.util.List;
import java.util.Map;
import java.util.OptionalInt;
import java.util.stream.Stream;

public class NullUnlistedTypes {
    public Iterable<String> first() {
        return null;
    }

    public OptionalInt second() {
        return null;
    }

    public Stream<String> third() {
        return null;
    }

    public Map.Entry<String, String> fourth() {
        return null;
    }

    public List<String>[] fifth() {
        return null;
    }

    public String sixth() {
        return null;
    }
}
