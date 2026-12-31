// java-kind: library

package com.example;

import java.util.Optional;

public class BoundedWildcard {
    private Optional<? extends Number> upper;

    private Optional<? super Integer> lower;

    private Optional<? extends Object> any;
}
