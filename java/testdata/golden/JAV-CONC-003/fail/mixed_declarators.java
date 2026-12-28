// java-kind: library

package com.example;

import java.text.DateFormat;
import java.text.SimpleDateFormat;

public class MixedDeclarators {
    private static DateFormat first = new SimpleDateFormat("yyyy-MM-dd"), second = null;
}
