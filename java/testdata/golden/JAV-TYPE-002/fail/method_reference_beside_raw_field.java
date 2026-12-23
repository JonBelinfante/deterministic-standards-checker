// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Supplier;

public class MethodReferenceBesideRawField {
    private List names;
    private final Supplier<ArrayList<String>> maker = ArrayList::new;
}
