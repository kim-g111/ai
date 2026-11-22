import re
def validate_rules(requirement, parsed):
    for rules1 in parsed.rules:
        if rules1.evidence not in requirement:
            print(rules1)
            raise ValueError(f"{rules1.rule_id}的证据不存在于原始需求中")
        else:
            print(f"{rules1.rule_id}校验通过")
    return True


def validate_time_consistency(parsed):
    for rule in parsed.rules:

        # 1. 提取 evidence 中的时间
        text_time = rule.evidence
        result_evidence = re.findall(r"\d+\s*(?:秒|分钟|小时|天)", text_time)
        print(result_evidence)
        # 2. 提取 description 中的时间
        text_time = rule.description
        result_description = re.findall(r"\d+\s*(?:秒|分钟|小时|天)", text_time)
        print(result_description)
        # 3. 判断两者是否一致
        if result_evidence != result_description:
            print("时间不一致")
            raise ValueError(f"{rule.rule_id}时间不一致:"f"原始证据={result_evidence}"f"业务描述={result_description}")
    return True

def validate_business_rules(requirement, parsed):

    # 1. 调用 evidence 校验函数
    validate_rules(requirement, parsed)

    # 2. 调用时间一致性校验函数
    validate_time_consistency(parsed)

    # 3. 全部通过后返回 True
    return True