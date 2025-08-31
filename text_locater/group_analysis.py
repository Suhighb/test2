import pandas as pd

# 指标分组
# TODO: 引入更多准则，优化分组
def inds_grouping(sheet):
    sheet.df.loc[1, '组别'] = 0
    last_inds = sheet.df.loc[1, '指标内容'].split(":")  
    for i in range(2,len(sheet.df)+1):
        inds = sheet.df.loc[i, '指标内容'].split(":")
        # 同组的条件：第一或第二个指标相同  
        if inds[0] == last_inds[0] or (len(inds) > 1 and len(last_inds) > 1 and inds[1] == last_inds[1]):
            sheet.df.loc[i, '组别'] = sheet.df.loc[i-1, '组别']
        else:
            sheet.df.loc[i, '组别'] = sheet.df.loc[i-1, '组别'] + 1
        last_inds = inds

# 获取指标组对应的页码，一定程度上起到填充空缺的作用
# TODO: 投票取最值，但会不会遗漏？
# 投票选举法
def get_group_pages(sheet):
    threshold = 0.4
    group_count = sheet.df.loc[len(sheet.df), '组别']+1
    # result = open('group_result.txt', 'a', encoding='utf-8')
    for i in range(group_count):
        group_indexes = sheet.df[sheet.df['组别'] == i].index
        page_dict = {}
        for j in group_indexes:
            page_list = [x for x in sheet.df.loc[j, '页码'].split(',') if x != '']
            for p in page_list:
                if p not in page_dict:
                    page_dict[p] = 1
                else:
                    page_dict[p] += 1
        sorted_list = sorted(list(page_dict.items()), key=lambda x: x[1], reverse=True)
        # print(sorted_list,file=result)
        result_pages = []
        for k in range(len(sorted_list)):
            key,val = sorted_list[k]
            if val > threshold*sorted_list[k-1][1]:
                result_pages.append(int(key))
            else:
                break
        for j in group_indexes:
            sheet.df.loc[j, '页码'] = ",".join([str(x) for x in sorted(result_pages)])
    # result.close()