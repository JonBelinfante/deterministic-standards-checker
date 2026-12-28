// java-kind: library

package com.example;

/** Holder. */
public class ConstructorsOwnLine {
    /** Creates. */
    @Inject
    public ConstructorsOwnLine() {
    }

    @Inject
    ConstructorsOwnLine(Dep dep) {
    }

    @Inject
    <T> ConstructorsOwnLine(T dep, int count) {
    }

    /** Pair. */
    public record Range(int low, int high) {
        @Deprecated
        public Range {
        }
    }

    /** Pair. */
    record Span(int low, int high) {
        @Deprecated
        Span {
        }
    }
}
