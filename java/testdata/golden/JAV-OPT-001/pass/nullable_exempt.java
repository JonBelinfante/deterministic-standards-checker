// java-kind: library

package com.example;

import java.util.List;
import javax.annotation.Nullable;

public class NullableExempt {
    @Nullable
    public List<String> find(String key) {
        return null;
    }
}
