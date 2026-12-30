// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.function.Supplier;

public class MethodReferenceRaw {
    private final Supplier<ArrayList<String>> maker = ArrayList::new;
}
