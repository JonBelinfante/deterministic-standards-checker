// java-kind: library

package com.example;

import java.util.List;

public class CastRaw {
    List<String> convert(Object value) {
        return (List) value;
    }
}
