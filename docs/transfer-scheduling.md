# Transfer scheduling

`POST /api/transfers/schedule` accepts one `next_run` assignment in the
`recurrence_rule` string. For example, `{"recurrence_rule":"next_run = '2030-01-02'"}`
returns `{"next_run":"2030-01-02"}`.

Use a quoted string, a finite numeric literal or `None`. An empty or omitted
rule returns `{"next_run":null}`. The service rejects rules longer than 256
characters, computed expressions and additional statements with HTTP 400.
