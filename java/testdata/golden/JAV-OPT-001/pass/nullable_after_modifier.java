// java-kind: library

package com.example;

import java.util.List;
import javax.annotation.Nullable;

public class NullableAfterModifier {
    public @Nullable List<String> find() {
        return null;
    }
}
